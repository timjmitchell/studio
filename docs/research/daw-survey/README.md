# DAW vocabulary survey

> 🚧 This is research from 2026-12-10, for [studio-vocabulary.md §5.4](../studio-vocabulary.md).
> Nothing here is decided, and nothing in [docs/ontology/](../../ontology/) has changed. §5 lists
> what the findings suggest for the concepts, for Tim to decide.

This survey tests Tim's hypothesis that DAWs share a critical vocabulary: the edit view and the
mix view, tracks and what the UI shows of them, and how routing works. It reads what each
developer says instead of starting from prior knowledge. Three agents each read one manual with
the same list of topics, and cited every term by line. Their surveys are the source for
everything below:

| DAW | Survey | Manual |
|---|---|---|
| Logic Pro | [logic-pro.md](logic-pro.md) | [logic-pro-mac-user-guide.md](../../../data/manuals/daw-video/logic-pro-mac-user-guide.md), including its glossary |
| LUNA 3.0 | [luna.md](luna.md) | [LUNA-3.0-Manual.md](../../../data/manuals/plugins/LUNA-3.0-Manual.md), which has no glossary of DAW terms |
| Ableton Live 12 | [ableton-live.md](ableton-live.md) | [Ableton-Live-12-Manual.md](../../../data/manuals/daw-video/Ableton-Live-12-Manual.md) |

The agents marked anything they inferred rather than read with 🔶. The Studio Ontology column
comes from the [2011 paper](../papers/Fazekas-Sandler-2011-Studio-Ontology-Framework.md), because
its files couldn't be reached (see [studio-vocabulary.md §3](../studio-vocabulary.md#3-published-taxonomies)).

## 1. Side by side

Each row is an idea the topics asked about, named with the label we use today where there is
one. Each cell is that DAW's own term, cited in its survey. A dash means none was found.

| Idea | Logic Pro | LUNA | Ableton Live | Studio Ontology (paper) |
|---|---|---|---|---|
| The whole document | project | session | Live Set, kept in a Live Project folder | MultitrackProject |
| Tracks as rows along time (Tim's "edit view") | Tracks area, formerly Arrange area | Timeline view | Arrangement View | — |
| A grid of clips to launch | Live Loops grid (rows are tracks, columns are scenes) | — | Session View (columns are tracks, rows are scenes) | — |
| Channel strips side by side (Tim's "mix view") | Mixer | Mixer view | the mixer section, shown in either view | the Audio Mixer Ontology |
| Track | track | track | track | MediaTrack, AudioTrack |
| How a track relates to a channel | "Each track is assigned to a channel strip". Several tracks can share one, and aux and output strips have no track | One object: a new track creates its channel strip | The track is the channel. Live has no channel-strip noun | Tracks "may correspond to input channels or created in an ad hoc way" |
| Channel | channel strip | channel strip, channel | — | Channel |
| Item on a track | region | clip | clip (a Session clip or an Arrangement clip) | Clip, AudioClip |
| Song sections | arrangement markers on the Arrangement track | markers | locators. Scenes are launch rows | — |
| Repeat range | cycle area | Loop Playback, Loop ruler | Arrangement Loop | — |
| Punch | punch in and out, Autopunch with its own locators | punch-in with a selection. Punch-out isn't named | Punch-In and Punch-Out, at the loop's start and end | — |
| Count-in | count-in | Count In | count-in | — |
| Click | metronome | Click | metronome | — |
| Takes | take, take folder | Take (a Track Version made by loop recording), Track Versions | take, take lanes | — |
| Comping | comp, comping | comp, compilation track | comp, Comping | — |
| Processing in series | Audio Effect slot, formerly Insert slot | Inserts row (Standard, Unison, Record FX), plus Extension rows | device chain. "Insert" is only a verb | InsertTerminal |
| Send | send ("aux send"). Post Pan, Post Fader or Pre Fader on each send | Send, with a pre-fader button on each send | Send. Pre or Post is set on each return track | — |
| Bus | a routing path, not a strip | a route that always exists as a Bus track, one of LUNA's track types | — | Bus |
| Return | — (the aux channel strip does the job) | — (the bus track, and a "bus returns" row) | return track | — |
| A track that sums other tracks | summing stack. A folder stack doesn't sum | Folder track, which is a bus | Group Track, "a special kind of summing container" | — |
| VCA | VCA channel strip. A folder stack's master "functions as a VCA master fader" | — | — | — |
| Main output | Stereo Out, an output channel strip. The master channel strip only sets overall gain | Main Output track | Main track | — |
| Record arm | Record Enable | Record enable | Arm | — |
| Input monitoring | Input Monitoring | Input enable | Monitor: In, Auto or Off | — |
| Mute | Mute | Mute | Track Activator | — |
| Monitor mix | — ("a separate headphone mix", built from auxes) | Cue, from the Apollo's cue mix buses | — ("a separate monitor mix", built from Pre sends). Cue is pre-listening | — |
| Render to audio | bounce, Bounce in Place | Bounce (mix down in place, inside the session). Mixdown exports a file | Bounce Track in Place. Export Audio renders a file | Mixing and Transform events |
| Freeze | Freeze | Freeze | Freeze Track (the manual is inconsistent about whether it is current) | — |
| Stems | Stem Splitter separates sources | stems in a mixdown, and Stem separation | Stem Separation. "Stems" means rendered parts once | — |
| A saved channel | channel strip setting, patch | Track Preset | Rack, device preset | — |
| Template | template | session template | template Set, Default Set | — |

## 2. What the comparison shows

The hypothesis holds for the ideas, and not for the words. Nearly every idea in the table exists
in all three DAWs. The timeline view, the mixer, tracks, items on tracks, takes, comping, sends, a
summing container, a main output, record arm, input monitoring, bounce, freeze and templates are
all there. The ideas missing from at least one DAW are few: a bus (Live), a return term (Logic and
LUNA), a VCA (LUNA and Live), a channel-strip noun (Live), a named monitor mix (Logic and Live) and
a clip-launch grid (LUNA).

The words agree much less. All three use track, send, take, comp, count-in, freeze, solo and
template. Two of three use clip (LUNA and Live), Main (LUNA and Live) and channel strip (Logic and
LUNA). Everything else differs. For example, the whole document is a project, a session or a Live
Set, and the repeat range is a cycle area, a loop or an Arrangement Loop.

The timeline side agrees more than the mixer side. Tracks along time with items on them are the
same idea everywhere. The mixer's structure differs:

- The track and the channel are separate in Logic, one object in LUNA, and the same thing in Live.
- A bus is a routing path in Logic, a route that always exists as a Bus track in LUNA, and absent
  in Live. LUNA lists the Bus track among its track types (LUNA manual L2207–2217).
- A return is a track type only in Live.
- Only Logic has VCAs.
- Logic splits the main output into Stereo Out and a master channel strip that only sets gain.

None of the three manuals describes the timeline as tape. Logic and LUNA describe the mixer as a
console. Logic's channel strip is "A virtual representation of a channel strip on a mixing
console", and LUNA's Mixer view "presents an analog console-like layout". Live makes neither
comparison, and likens its Arrangement to "all traditional sequencing programs". Tape turns up only
for parts. For example, Logic compares Record Enable buttons to "a hardware multitrack recorder",
LUNA's tape is a sound emulation in a mixer slot, and Live's automation returns to the state
"written 'on tape'". The tape framing of a track in [model §4.7](../../ontology/model.md#47-starting-concepts-for-mixing-and-monitoring)
is ours. Of the published sources, only the Studio Ontology's multitrack module carries it.

## 3. False friends

These words mean different things in different DAWs, or something other than their studio sense.
An agent that reads one of them has to know which device it came from.

| Word | Logic Pro | LUNA | Ableton Live | Ordinary studio sense |
|---|---|---|---|---|
| session | Session Players, a feature | the whole document | Session View, the clip-launch grid | a recording day, or a DAW project |
| cue | — | a monitor mix | pre-listening, as on a DJ mixer | a monitor mix |
| loop | an Apple Loops file | the repeat range | the repeat range (Arrangement Loop) | a repeated section |
| bounce | render to an audio file | replace tracks inside the session | commit to audio on new tracks | render to a file |
| main / master | the master channel strip only sets gain; Stereo Out is the main output | Main Output track | Main track | the final mix bus |
| monitor | input monitoring (the Input Monitoring button) | the main monitor mix on the Apollo | input monitoring | the main monitors |
| arm | Record Enable | ARM is Accelerated Realtime Monitoring | Arm is record arm | record arm |
| version | — (Logic says alternatives, for projects and tracks) | a session save point, or a track playlist | — | one way of doing a song (our sense) |
| channel | a channel strip, or a MIDI channel | a channel strip | an interface input or output | a path through a mixer |
| aux | the aux channel strip (return, subgroup, submix) | Aux-style processing on a bus, or Apollo's ARM Aux buses | a track monitoring its input | an aux send or bus |
| stems | source separation | mixdown files, or source separation | source separation, rendered parts once | submixes rendered to files |
| folder | a region container; a folder stack doesn't sum | a Folder track sums, as a bus | Group Track can be "purely a 'folder' track" | a visual grouping |

## 4. Against the Studio Ontology

The paper's Audio Mixer Ontology is "modelled after a generalised blueprint of mixing consoles
obtained from studying several commercial hardware designs, however software implementations were
also taken into account". It defines Channel, Bus and InsertTerminal, with properties for fader
level, panning, equalisation, routing and automation. The Multitrack Ontology defines
MultitrackProject, MediaTrack, AudioTrack and AudioClip. A small Edit Ontology records edit
decisions as events on the timeline.

Those terms anchor the core nouns: project, track, clip, channel, bus and insert. They fit LUNA
best, because LUNA's tracks, clips, channels and bus tracks line up with them one to one. Live's
track-as-channel and Logic's bus-as-path fit less well. The paper names nothing for a return, a
summing container, a VCA, a main output, takes, the repeat range or the count-in. Whether the
module files do is to check, once they can be reached.

## 5. What this suggests for the concepts

These are candidates for coverage checks ([studio-vocabulary.md §5.3](../studio-vocabulary.md#53-a-coverage-check)),
not decisions.

- The concept `session` uses the word Logic and Live use for something else. Its alt label "DAW
  project" is the neutral term. Whether the label changes is Tim's call.
- The concept `region` uses Logic's word. LUNA, Live and the Studio Ontology all say clip, which is
  already an alt label.
- The concept `track` says "In a DAW, a track feeds a channel". That is true of Logic. In LUNA and
  Live the track and the channel are one object.
- The concept `bus` has the alt labels "aux" and "send", but the three DAWs use bus, aux and send
  for different things.
- A track that sums other tracks exists in all three DAWs under three names: summing stack, Folder
  track and Group Track. `submix` names the purpose. The container is the mechanism, which is the
  case the `implements` relation was meant for.
- The DAW's main output is not the main mix. LUNA itself separates its Main Output track from the
  Apollo's main monitor mix. The concepts have `main-mix` but nothing for a DAW's main output.
- All three DAWs have a timeline view, a mixer view, a repeat range, punch, a count-in, takes,
  comping, record arm, input monitoring, bounce and freeze, each under different words. By the
  cost reasoning in [studio-vocabulary.md §5.2](../studio-vocabulary.md#52-what-a-coverage-check-can-decide),
  an idea that three devices name differently is where a common concept pays off. None of these is
  a concept yet.
- The kind `DAW` holds for all three. A clip-launch grid is a capability Logic and Live share and
  LUNA lacks, so it belongs on the devices, not in the kind.

## 6. Limits

The survey covers three DAWs, one manual each, read by agents on 2026-12-10. Some cells rest on an
agent's inference, marked 🔶 in the survey files. For example, that LUNA's sends are post-fader by
default is inferred, and Live's manual contradicts itself on whether Freeze Track is current. The
Studio Ontology column comes from the paper only. GarageBand and the other hosts in the studio
weren't surveyed.
