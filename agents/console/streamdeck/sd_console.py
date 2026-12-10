# /// script
# requires-python = ">=3.11"
# dependencies = ["mido", "python-rtmidi"]
# ///
"""Stream Deck + → UAD Console, over Mackie Control. Replaces UA Midi Control.

The script plays the DAW side of Mackie Control (MCU). It creates one virtual MIDI port pair
per Mackie unit, 8 strips each, and the Stream Deck MIDI plugin's Mackie Control actions talk to
those. Strip moves become UA Mixer Engine commands; Console's state goes back as Mackie
feedback, so the plugin can show channel names on the touch strip, light Mute/Solo and draw the
fader.

Slots come from map.toml in order: slot 1-8 = unit 1 strips 1-8, slot 9-16 = unit 2 strips 1-8.
So page 1 = unit 1 strips 1-4, page 2 = unit 1 strips 5-8, page 3 = unit 2 strips 1-4.

  Ports       'Console MCU 1', 'Console MCU 2' (each a MIDI source and destination, created
              by this script, so the script must be running for the plugin to see them)
  Mute        note 16+s           toggles Mute          LED = Mute state
  Solo        note 8+s            toggles Solo          LED = Solo state
  Fader       pitch bend, ch s    sets FaderLevel       sent back when Console changes
  V-Pot turn  CC 16+s (relative)  nudges FaderLevel (--step dB per tick)
  Select / V-Pot push  note 24+s / 32+s   brings UAD Console to the front
  LCD         upper row = channel name, lower row = fader dB (7 characters per strip)
(s = strip 0-7 within the unit.)

A slot whose input is hidden or inactive in the loaded session ignores its controls and shows
'--' on the LCD.

DRY RUN BY DEFAULT: it reads Console state (get / subscribe only) and logs what it *would* set.
Pass --live to write to the engine. Bringing Console to the front happens in both modes; it
only switches apps and doesn't touch the engine.

The Stream Deck MIDI plugin (4.4) hangs (settings page stuck on "loading", no names, keys dead)
if it gets Mackie feedback, or an answer to its connection query, while it's starting up. So each
unit stays quiet until the plugin's first message, never answers the query, and starts feedback
2 s later; a new query (plugin restart) pauses feedback again. --silent sends nothing back at all.

Quit UA Midi Control first. The engine gets one connection, throttled; a burst of new
connections crashed it once (docs/studio/inventory.md R15). It reconnects at most once every
few seconds.

Usage:
    uv run agents/console/streamdeck/sd_console.py              # dry run
    uv run agents/console/streamdeck/sd_console.py --live
    uv run agents/console/streamdeck/sd_console.py --monitor    # log raw MIDI from the plugin too
"""

from __future__ import annotations

import argparse
import json
import socket
import subprocess
import threading
import time
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import mido

HERE = Path(__file__).resolve().parent
HOST, PORT = "127.0.0.1", 4710
THROTTLE_S = 0.03            # minimum gap between messages to the engine
RECONNECT_S = 3.0            # minimum gap between connection attempts
REFRESH_S = 3.0              # resend all feedback this often (catches a Stream Deck app restart)
READY_DELAY_S = 2.0          # wait after the plugin's first message before sending feedback
HOLD_S = 0.5                 # don't echo the fader back while the knob is moving
FADER_MIN, FADER_MAX = -144.0, 12.0
CONSOLE_APP = "UAD Console"
WATCH = ("Name", "StereoName", "Stereo", "Mute", "Solo", "FaderLevel", "ChannelHidden", "Active")
PORT_NAME = "Console MCU {}"
STRIPS = 8
ABBREV = {"VIRTUAL": "Virt"}              # Mackie LCD has 7 characters per strip

# Mackie Control note numbers (strip s = 0-7)
REC, SOLO, MUTE, SELECT, VPOT_PUSH, TOUCH = 0, 8, 16, 24, 32, 104
SYSEX_HDR = (0x00, 0x00, 0x66)          # Mackie manufacturer id
UNIT_IDS = (0x14, 0x15)                 # MCU main, MCU extender (sysex model id)

# Fader taper: Mackie position (0-1) ↔ dB, linear between points. 0 dB sits at 3/4.
TAPER = [(0.0, FADER_MIN), (0.02, -60.0), (0.15, -40.0), (0.30, -30.0), (0.45, -20.0),
         (0.60, -10.0), (0.75, 0.0), (0.87, 6.0), (1.0, FADER_MAX)]


def log(msg: str) -> None:
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def pos_to_db(p: float) -> float:
    p = min(max(p, 0.0), 1.0)
    if p <= 0.0:
        return FADER_MIN
    for (p0, d0), (p1, d1) in zip(TAPER, TAPER[1:]):
        if p <= p1:
            if p0 == 0.0:                    # bottom segment: off until the first point
                return d1 if p >= p1 else FADER_MIN
            return round(d0 + (d1 - d0) * (p - p0) / (p1 - p0), 2)
    return FADER_MAX


def db_to_pos(db: float) -> float:
    if db <= -60.0:
        return 0.0 if db <= FADER_MIN + 1 else 0.02
    for (p0, d0), (p1, d1) in zip(TAPER[1:], TAPER[2:]):
        if db <= d1:
            return p0 + (p1 - p0) * (db - d0) / (d1 - d0)
    return 1.0


# ---------------------------------------------------------------------------------------------
# Engine: one throttled connection, a reader thread, gets matched to replies by path.

class Engine:
    def __init__(self, on_change):
        self.on_change = on_change          # called with (path_without_/value, data)
        self.sock: socket.socket | None = None
        self.send_lock = threading.Lock()
        self.last_send = 0.0
        self.last_connect = 0.0
        self.waiters: dict[str, list] = {}
        self.subs: list[str] = []

    def connect(self) -> None:
        wait = self.last_connect + RECONNECT_S - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        self.last_connect = time.monotonic()
        self.sock = socket.create_connection((HOST, PORT), timeout=3)
        self.sock.settimeout(None)
        threading.Thread(target=self._read, args=(self.sock,), daemon=True).start()
        for p in self.subs:                 # resubscribe after a reconnect (caller holds send_lock)
            time.sleep(THROTTLE_S)
            self.sock.sendall(f"subscribe {p}".encode() + b"\0")
        log("engine: connected")

    def _send(self, line: str) -> None:
        with self.send_lock:
            if self.sock is None:
                self.connect()
            gap = self.last_send + THROTTLE_S - time.monotonic()
            if gap > 0:
                time.sleep(gap)
            self.sock.sendall(line.encode() + b"\0")
            self.last_send = time.monotonic()

    def _read(self, sock: socket.socket) -> None:
        buf = b""
        try:
            while True:
                chunk = sock.recv(65536)
                if not chunk:
                    break
                buf += chunk
                *msgs, buf = buf.split(b"\0")
                for raw in msgs:
                    if raw:
                        self._dispatch(json.loads(raw))
        except (OSError, json.JSONDecodeError) as e:
            if self.sock is not sock:       # closed on purpose
                return
            log(f"engine: read error {e!r}")
        if self.sock is sock:
            log("engine: connection closed")
            self.sock = None

    def _dispatch(self, msg: dict) -> None:
        path, data = msg.get("path"), msg.get("data")
        w = self.waiters.pop(path, None)
        if w:
            w[1] = data
            w[0].set()
            return
        if path and path.endswith("/value"):
            self.on_change(path[: -len("/value")], data)

    def get(self, path: str, timeout: float = 3.0):
        w = [threading.Event(), None]
        self.waiters[path] = w
        self._send(f"get {path}")
        if not w[0].wait(timeout):
            self.waiters.pop(path, None)
            raise TimeoutError(f"no reply for {path}")
        return w[1]

    def subscribe(self, path: str) -> None:
        self._send(f"subscribe {path}")
        self.subs.append(path)

    def set(self, path: str, value) -> None:
        self._send(f"set {path}/value {json.dumps(value)}")

    def close(self) -> None:
        if self.sock:
            for p in self.subs:
                try:
                    self._send(f"unsubscribe {p}")
                except OSError:
                    pass
            sock, self.sock = self.sock, None
            sock.close()


# ---------------------------------------------------------------------------------------------
# Slots

@dataclass
class Slot:
    n: int
    device: int
    input: int
    label: str
    state: dict = field(default_factory=dict)
    moved: float = 0.0                       # last time the Stream Deck moved this fader

    @property
    def base(self) -> str:
        return f"/devices/{self.device}/inputs/{self.input}"

    @property
    def usable(self) -> bool:
        return bool(self.state.get("Active")) and not self.state.get("ChannelHidden")

    @property
    def name(self) -> str:
        """Console shows StereoName for a linked pair, Name for a mono channel."""
        if self.state.get("Stereo") and self.state.get("StereoName"):
            return self.state["StereoName"]
        return self.state.get("Name") or self.label

    @property
    def short(self) -> str:
        """The name for the 7-character Mackie LCD."""
        name = self.name
        for long, abbr in ABBREV.items():
            name = name.replace(long, abbr)
        return name[:7]

    @property
    def unit(self) -> int:
        return (self.n - 1) // STRIPS

    @property
    def strip(self) -> int:
        return (self.n - 1) % STRIPS


def load_slots(path: Path) -> dict[int, Slot]:
    data = tomllib.loads(path.read_text())
    slots: dict[int, Slot] = {}
    n = 0
    for page in data["page"]:
        for s in page["slots"]:
            n += 1
            if s:
                slots[n] = Slot(n, s["device"], s["input"], s.get("label", ""))
    return slots


# ---------------------------------------------------------------------------------------------
# Mackie units: a virtual port pair each, feedback out, control in

class Unit:
    def __init__(self, index: int, bridge: Bridge):
        self.index = index
        self.bridge = bridge
        self.name = PORT_NAME.format(index + 1)
        self.sysex_id = UNIT_IDS[min(index, len(UNIT_IDS) - 1)]
        self.lock = threading.Lock()
        self.ready_at: float | None = None   # feedback allowed from then on (see Bridge.handle)
        self.out = mido.open_output(self.name, virtual=True)
        self.inp = mido.open_input(self.name, virtual=True, callback=self.receive)

    def send(self, msg: mido.Message) -> None:
        with self.lock:
            self.out.send(msg)

    def receive(self, msg: mido.Message) -> None:
        try:
            self.bridge.handle(self, msg)
        except Exception as e:               # never let the MIDI thread die
            log(f"error handling {msg}: {e!r}")

    # feedback ------------------------------------------------------------------------------
    def led(self, note: int, on: bool) -> None:
        self.send(mido.Message("note_on", note=note, velocity=127 if on else 0))

    def fader(self, strip: int, pos: float) -> None:
        self.send(mido.Message("pitchwheel", channel=strip, pitch=round(pos * 16383) - 8192))

    def lcd(self, strip: int, upper: str, lower: str) -> None:
        for row, text in ((0, upper), (1, lower)):
            cells = text[:7].ljust(7)
            data = [ord(c) if 32 <= ord(c) < 127 else 32 for c in cells]
            # One id per unit. Sending both ids on 2026-12-09 coincided with the MIDI plugin
            # hanging, so don't.
            self.send(mido.Message("sysex", data=(*SYSEX_HDR, self.sysex_id, 0x12,
                                                  row * 56 + strip * 7, *data)))

    def close(self) -> None:
        self.inp.close()
        self.out.close()


# ---------------------------------------------------------------------------------------------
# Bridge

class Bridge:
    def __init__(self, slots: dict[int, Slot], live: bool, step: float, monitor: bool,
                 silent: bool = False):
        self.slots = slots
        self.by_base = {s.base: s for s in slots.values()}
        self.by_strip = {(s.unit, s.strip): s for s in slots.values()}
        self.live = live
        self.step = step
        self.monitor = monitor
        self.silent = silent                 # send nothing back to the Stream Deck (debugging)
        n_units = max(s.unit for s in slots.values()) + 1
        self.units = [Unit(i, self) for i in range(n_units)]
        self.engine = Engine(self.on_change)

    # state from the engine ---------------------------------------------------------------
    def start(self) -> None:
        for s in self.slots.values():
            for prop in WATCH:
                self.engine.subscribe(f"{s.base}/{prop}")
        time.sleep(0.5)
        for s in self.slots.values():
            flag = "" if s.usable else "  (hidden/inactive: ignored)"
            log(f"slot {s.n:2} = {self.units[s.unit].name} strip {s.strip + 1}: {s.name!r}"
                f" {s.state.get('FaderLevel', 0):.1f} dB mute={s.state.get('Mute')}"
                f" solo={s.state.get('Solo')}{flag}")
        self.refresh()

    def on_change(self, prop_path: str, data) -> None:
        base, _, prop = prop_path.rpartition("/")
        s = self.by_base.get(base)
        if not s or prop not in WATCH:
            return
        old = s.state.get(prop)
        s.state[prop] = data
        if old is not None and old != data:
            if prop != "FaderLevel":
                log(f"console: slot {s.n} {s.name!r} {prop} {old} → {data}")
            self.feedback(s)

    def feedback(self, s: Slot) -> None:
        ready = self.units[s.unit].ready_at
        if self.silent or ready is None or time.monotonic() < ready:
            return
        u, st, on = self.units[s.unit], s.strip, s.usable
        u.led(MUTE + st, on and bool(s.state.get("Mute")))
        u.led(SOLO + st, on and bool(s.state.get("Solo")))
        db = float(s.state.get("FaderLevel") or FADER_MIN)
        if time.monotonic() - s.moved > HOLD_S:
            u.fader(st, db_to_pos(db) if on else 0.0)
        lower = ("-inf" if db <= FADER_MIN + 1 else f"{db:+.1f}") if on else "--"
        u.lcd(st, s.short if on else "--", lower)

    def refresh(self) -> None:
        for s in self.slots.values():
            self.feedback(s)

    # Mackie messages from the Stream Deck ------------------------------------------------
    def handle(self, unit: Unit, msg: mido.Message) -> None:
        if unit.ready_at is None:
            # The plugin hangs if it gets feedback while it's starting up. Its first message
            # (usually the Mackie connection query) means it's up; start feedback a bit later.
            unit.ready_at = time.monotonic() + READY_DELAY_S
            threading.Timer(READY_DELAY_S + 0.1, self.refresh).start()
            log(f"{unit.name}: Stream Deck connected; feedback starts in {READY_DELAY_S:.0f} s")
        if self.monitor:
            log(f"midi in {unit.name}: {msg}")
        if msg.type == "sysex":
            self.sysex(unit, msg)
        elif msg.type == "note_on" and msg.velocity > 0:
            group, st = divmod(msg.note, 8)
            s = self.by_strip.get((unit.index, st)) if msg.note < TOUCH else None
            if msg.note in range(SELECT, SELECT + 16):        # Select or V-Pot push
                self.bring_console_forward()
            elif s and group * 8 == MUTE:
                self.toggle(s, "Mute")
            elif s and group * 8 == SOLO:
                self.toggle(s, "Solo")
            elif msg.note < TOUCH:
                log(f"unused Mackie note {msg.note} on {unit.name}")
        elif msg.type == "pitchwheel":
            s = self.by_strip.get((unit.index, msg.channel))
            if s:
                self.set_fader(s, pos_to_db((msg.pitch + 8192) / 16383))
        elif msg.type == "control_change" and 16 <= msg.control < 24:
            s = self.by_strip.get((unit.index, msg.control - 16))
            if s:
                ticks = (msg.value & 0x3F) * (-1 if msg.value & 0x40 else 1)
                cur = float(s.state.get("FaderLevel") or FADER_MIN)
                self.set_fader(s, min(max(cur + ticks * self.step, -60.0), FADER_MAX))

    def sysex(self, unit: Unit, msg: mido.Message) -> None:
        d = msg.data
        if self.silent:
            log(f"{unit.name}: sysex (silent, not answered) {bytes(d).hex(' ')}")
            return
        if len(d) >= 5 and tuple(d[:3]) == SYSEX_HDR and d[4] == 0x01:
            # Host connection query. Deliberately not answered: on 2026-12-09 the plugin hung
            # whenever the script answered it (zeros or the proper challenge response) or sent
            # feedback during its startup, and worked when the script stayed quiet.
            log(f"{unit.name}: Mackie connection query (not answered)")
            if time.monotonic() > (unit.ready_at or 0):    # plugin restarted: pause feedback
                unit.ready_at = time.monotonic() + READY_DELAY_S
                threading.Timer(READY_DELAY_S + 0.1, self.refresh).start()
        else:
            log(f"{unit.name}: sysex {bytes(d).hex(' ')}")

    def toggle(self, s: Slot, prop: str) -> None:
        if not s.usable:
            log(f"ignored: slot {s.n} {s.name!r} is hidden/inactive")
            return
        new = not s.state.get(prop)
        self.write(s, prop, new, f"{prop} {s.state.get(prop)} → {new}")

    def set_fader(self, s: Slot, db: float) -> None:
        if not s.usable:
            return
        s.moved = time.monotonic()
        cur = float(s.state.get("FaderLevel") or FADER_MIN)
        if abs(db - cur) < 0.01:
            return
        db = round(db, 2) + 0.0              # no "-0.0"
        self.write(s, "FaderLevel", db, f"fader {cur:.2f} → {db:.2f} dB")

    def write(self, s: Slot, prop: str, value, desc: str) -> None:
        if self.live:
            self.engine.set(f"{s.base}/{prop}", value)
            log(f"SET   slot {s.n} {s.name!r}: {desc}")
        else:
            log(f"would slot {s.n} {s.name!r}: {desc}   [dry run: set {s.base}/{prop}/value"
                f" {json.dumps(value)}]")

    def bring_console_forward(self) -> None:
        subprocess.run(["open", "-a", CONSOLE_APP], check=False)
        log(f"brought {CONSOLE_APP} to the front")

    def close(self) -> None:
        self.engine.close()
        for u in self.units:
            u.close()


# ---------------------------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--live", action="store_true", help="write to the engine (default: dry run)")
    ap.add_argument("--monitor", action="store_true", help="also log every incoming MIDI message")
    ap.add_argument("--silent", action="store_true",
                    help="send nothing back to the Stream Deck (no names, lights, handshake)")
    ap.add_argument("--map", type=Path, default=HERE / "map.toml")
    ap.add_argument("--step", type=float, default=0.5, help="dB per V-Pot tick")
    args = ap.parse_args()

    if subprocess.run(["pgrep", "-x", "UA Midi Control"], capture_output=True).returncode == 0:
        log("WARNING: UA Midi Control is running; quit it first")

    taken = [n for n in mido.get_input_names() if n.startswith(PORT_NAME.format(""))]
    if taken:
        raise SystemExit(f"Mackie ports already exist ({', '.join(taken)}): another copy of this"
                         " script is probably running. Stop it first (pgrep -lf sd_console.py).")

    slots = load_slots(args.map)
    bridge = Bridge(slots, args.live, args.step, args.monitor, args.silent)
    log(f"{'LIVE' if args.live else 'DRY RUN'}: {len(slots)} slots from {args.map.name},"
        f" Mackie ports {', '.join(repr(u.name) for u in bridge.units)}")
    bridge.start()
    try:
        while True:
            time.sleep(REFRESH_S)
            bridge.refresh()
    except KeyboardInterrupt:
        pass
    finally:
        bridge.close()
        log("stopped")


if __name__ == "__main__":
    main()
