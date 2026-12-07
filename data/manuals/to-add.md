# Manuals to add

This page lists gear and software that Tim owns or uses and that has no manual in
`data/manuals/` yet. To add one, register it in [sources.toml](sources.toml), run
`uv run scripts/convert_manuals.py` and `uv run kb/index.py`, and remove its row here. The
list came from the first inventory pass (2026-10-11), and the question ids ([I#]) are in the
[open questions](../../docs/studio/inventory.md#10-open-questions).

The priority says how much a manual would help an agent. High is hardware with ports, routing or
MIDI that an agent needs to reason about. Med is gear or software that's used often. Low is
software where the installed version plus a look at the developer's site is usually enough.

## Hardware

| Item | Status | Priority | What a manual would add | Where to get it |
|---|---|---|---|---|
| Apollo x8 (HEXA) | owned, main interface | High | Rear-panel I/O, levels, ADAT and S/PDIF, front-panel controls | UA support (probably the same Zendesk fetch as the Console manual) |
| Apollo Twin X (QUAD) | owned, monitor controller | High | Front-panel monitor and headphone controls, LINE 3/4 outputs | UA support |
| UAD-2 Satellite TB3 (QUAD) | owned | Low | It's DSP only, with few controls | UA support |
| Mackie HR824 | owned, studio monitors | Med | Rear-panel EQ and acoustic-space switches, whose settings are worth recording | Mackie (HR824 or mk2? [I13]) |
| Sony MDR-7506 | owned, on Twin X HP | Low | Little to configure | |
| Shure PSM300 (transmitter and bodypack) | owned, in-ears on x8 7/8 | Med | Channel and frequency, stereo or mixed mode, levels | Shure |
| Gator Cableworks Backline 6-channel snake | owned, into x8 mic 1–4 | Low | It's passive, so only the channel map matters | |
| Roland UM-ONE | owned, USB to DIN MIDI | Med | Driver modes ([I8]) | Roland |
| Elgato Stream Deck | owned? [I10] | Med | It drives Console over IAC MIDI, which is useful for automation | Elgato |
| Mac Studio (M1 Max) | owned | Low | Ports and the Thunderbolt bus layout | Apple |
| Samsung Portable SSD X5 | owned, Logic projects | Low | | Samsung |
| Mics: the dynamic on snake 1, the condenser on snake 3, an SM57 | owned [I13] | Med | Polar pattern, pad and filter switches, for recall | Tim, then the developer |
| Guitars and basses | owned | Med | Which pickups, GK and T-Bender each has ([I11], [I12]) | Tim |
| MOD5 device ("Mod5", "Mod5 IR" in Console sessions) | owned? | Med | What it is ([I15]) | Tim |
| TC Electronic pedal (TonePrint app) | owned? | Low | Which pedal ([I15]) | Tim |
| "O2" ("A2 Pedalboard O2", "PB O2" in Console sessions) | ? | Med | What it is ([I15]) | Tim |
| Samsung LC34G55T and LG displays | owned | Low | | |

## Software

| Item | Version 🏷 | Priority | Notes |
|---|---|---|---|
| Arturia V Collection (41 instruments) | | Low | Each instrument's name says what it emulates |
| Native Instruments Kontakt 8 | 8.13.1 | Low | The libraries matter more than the player |
| IK AmpliTube 5, TONEX software, MODO BASS 2 | 5.10.9 / 1.12.1 / 2.0.4 | Med | The TONEX pedal manual is here; the software's isn't |
| Antares Auto-Tune suite, AVOX, Harmony Engine | | Low | |
| iZotope Ozone 12, Neutron 5, Nectar 4 | | Low | |
| FabFilter Pro-Q 3 | 3.22 | Low | |
| Toontrack EZdrummer, EZbass, EZkeys 2 | | Low | The SD3 manual is here |
| Sonarworks SoundID Reference | 5.13.5 | Med | It calibrates the HR824s and the MDR-7506s inside Console |
| Orchestral Tools SINE Player | 1.3.1 | Low | |
| UA Midi Control (Radu Varga) | 5.11.1 | Med | MIDI into Console, on the Stream Deck path |
| Guitar Pro 7 | | Low | The GP8 manual covers it |
| Moises, Jamzone, Stage Traxx 3 | | Low | Practice and backing-track tools |

## Planned gear

The planned gear in the [one-man-band live rig](../../docs/studio/rigs/one-man-band-live-rig.md)
has no manuals yet, and none of it is owned yet. It's listed in
[planned.toml](../inventory/planned.toml): the Boss VG-800 and GK-5, the NUX Optima Air, the
MOTU M4, AbleSet and a foot controller that isn't chosen yet.
