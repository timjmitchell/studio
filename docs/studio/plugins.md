# Plugins

This page groups the studio's plugins by family and records what each family emulates. It came
from the first inventory pass, read from the Mac on 2026-10-11 🏷. A hand-written list of
individual plugins would go stale in weeks, so the full list, versions and formats should come
from the probe script ([inventory roadmap](inventory.md#9-roadmap), item 3). The installed
apps and their versions are in [software.toml](../../data/inventory/software.toml).

On 2026-10-11 there were 380 AU, 144 VST3, 58 VST2 and 6 AAX plugins, all in
`/Library/Audio/Plug-Ins/`.

| Family | Count or examples | Version | Manual | What it emulates |
|---|---|---|---|---|
| UAD DSP (`UAD …`) | 224 | 11.8.0 (1176 Rev A) | [UAD Plug-Ins Manual](../../data/manuals/plugins/UAD-Plug-Ins-Manual.md) | The names give the reference device and often its revision: UA 1176 Rev A / LN Rev E / AE, Teletronix LA-2A Gray / Silver, Fairchild 660 / 670, Pultec EQP-1A, Neve 1073 / 1081 / 33609, SSL G Bus, API 2500, dbx 160, EMT 140 / 250, Lexicon 224 / 480L, Studer A800, Ampex ATR-102, and Marshall, Fender, Friedman, Diezel and ENGL amps |
| UAD Native (`uaudio_…`) | about 68 | | the same manual | The same emulations as the DSP versions, running on the Mac's CPU |
| Arturia V Collection | 41 instruments | | | Each one emulates an instrument: Mini V4 the Minimoog, Jup-8 V4 the Jupiter-8, DX7 V, CS-80 V4, Prophet-5 V, Mellotron V, B-3 V2… |
| Soundtoys | EchoBoy, Decapitator, PrimalTap, Little Plate… | 5.5.3 | Soundtoys guide | Some do, such as EchoBoy's echo styles and PrimalTap |
| Toontrack | Superior Drummer 3, EZdrummer, EZbass, EZkeys 2 | SD3 3.4.4 | SD3 manual | They play samples of real kits and instruments |
| Native Instruments | Kontakt 8 | 8.13.1 | | Sample libraries |
| IK Multimedia | AmpliTube 5, TONEX, MODO BASS 2 | 5.10.9 / 1.12.1 / 2.0.4 | | Amp models, captures of real amps, and a physically modelled bass |
| Antares | Auto-Tune Pro / Artist / Access / EFX+ / Slice / Vocodist, AVOX, Harmony Engine | | | |
| iZotope | Ozone 12 (and Elements), Neutron 5 Elements, Nectar 4 Elements, Audiolens | | | |
| Celemony | Melodyne | 5.4.2 | ✓ | |
| FabFilter | Pro-Q 3 | 3.22 | | |
| oeksound | soothe2 | | ✓ | |
| Klanghelm | VUMT deluxe | 2.6.0 | ✓ | A VU meter |
| Youlean | Loudness Meter 2 | 2.4.4 | ✓ | |
| Sonarworks | SoundID Reference | 5.13.5 | | Room and speaker calibration, used inside UAD Console |
| Orchestral Tools | SINE Player | 1.3.1 | | |
| Sonnox | Oxford Limiter (as a UAD plugin) | | ✓ | |
| Akai | VIP 3.0 | not found on the Mac | ✓ | Still used? ([I16](inventory.md#10-open-questions)) |

Several UAD plugins come in two implementations of the same emulation: a DSP version that runs
on the Apollo and Satellite chips, and a Native version that runs on the Mac's CPU (1176 Rev A,
LA-2A, Pultec, Neve 1073…). The ontology needs to allow for this: an emulation can have several
implementations, each with its own host. This is the implementation layer of the Studio
Ontology ([model](../ontology/model.md)).
