# Credits and licences

Nothing is copied from a film, a series or another game, and no face is modelled on a real person or an actor.
Everything below may be used commercially, with one condition: **the voices row says to check first**.

| What | Source | Licence |
|---|---|---|
| Pictures: **made by AI** for this game, from the descriptions in `tools/pictures` | FLUX.2 [klein] 4B, Black Forest Labs | Apache 2.0 (the model). Every picture was looked at by eye before it went in |
| The moving shot (Jesus speaking on the hill): **made by AI** from its picture | Wan2.2-TI2V-5B, Wan team, Alibaba, with its four-step "Turbo" version | Apache 2.0 |
| Depth of the pictures, so that they open up when you look around | Depth-Anything-V2-Small | Apache 2.0 |
| Sharpening of the pictures | Real-ESRGAN (realesr-general-x4v3) | BSD 3-Clause |
| Music | 19 pieces by **Scott Buckley**, www.scottbuckley.com.au. The full list is below | **CC BY 4.0: this credit has to stay in the game** (it is on the "عن اللعبة" page) |
| The short sounds of a blink, a memory and opening eyes | Written for this game. Instruments: VSCO 2 Community Edition and VCSL, Versilian Studios / Sam Gossner, with Ivy Audio / Simon Dalzell | CC0 |
| Voices: **made by AI**, no actor was recorded | ElevenLabs, elevenlabs.io (`tools/voice`) | **ElevenLabs terms, and they depend on the account's plan. See below** |
| Wind, fire, sea, rain, animals, cockerel, thunder | Made in this repository (`src/engine/audio.js`) | same as this repository |
| Amiri and Aref Ruqaa typefaces | via Fontsource | SIL OFL 1.1 |
| three.js | threejs.org | MIT |
| Face reader for the optional real blink | MediaPipe Tasks Vision and its Face Landmarker model, Google | Apache 2.0 |
| Capacitor | Ionic | MIT |
| Gospel text | Van Dyck Arabic translation, from the Bible files already in this repository | public domain |

## Music

Each piece: "[title]" by Scott Buckley, released under CC BY 4.0. www.scottbuckley.com.au. Changed here: cut to length, levelled, looped and mixed under voices (`tools/music/cuts.py`).

- Golden Hour (title screen)
- Hiraeth (prologue)
- Adrift Among Infinite Stars (the shepherds)
- Victor Lux (the angels, the voice at the river, and the empty tomb)
- First Snow (the manger)
- There Was a Time (the Jordan)
- Uprising (the storm)
- Cirrus (the sea grows still; the hill)
- With These Hands (the sermon)
- Unraveling (the blind man)
- Resolutions (he sees)
- At the End of All Things (the supper)
- The Long Dark (Gethsemane)
- Signal to Noise (the courtyard)
- Echoes (the cross)
- What We Don't Say (the ninth hour)
- Wayfarer (the garden at dawn)
- I Walk With Ghosts (the lake)
- Where Stars Fall (the end)

## Before selling the game or putting adverts in it

ElevenLabs gives commercial rights to sound made **during a paid subscription**. Sound made outside one may not be used commercially, and must name elevenlabs.io when it is shared.
The account that made these voices showed the plan "payg" (pay as you go) on 29 December 2026. Their help pages do not say clearly that this counts as a paid subscription.
So treat the voices as **not for commercial use** until ElevenLabs confirms it, or make them again on a paid plan with `tools/voice`.
Source: elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform

## Earlier versions

Versions 1 and 2 were drawn in 3D from other sources (MakeHuman, CMU motion capture, Poly Haven, a score played by sampled instruments). None of that is in the game any more. It is in this repository's history, with its own credits, up to commit 1c8b63f.
