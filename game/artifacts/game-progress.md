# شهود النور: progress

**Goal.** A first-person Arabic story about the life of Jesus, for a phone browser or APK. The player is always a witness, never Jesus. The eye is the control.

**State.** Version 3: a prologue, nine scenes and an epilogue play from start to end. The 3D figures of versions 1 and 2 are gone. Every shot is now a full-screen picture that looks like film, with depth, so it opens up when the player looks around.

**Why it changed.** The people in 3D still looked like a cartoon, there was a white ray of light nobody asked for, and the music was dull. Real skin, cloth and light on a phone are out of reach for characters drawn live, and within reach for pictures.

| Area | Where |
|---|---|
| Scenes | `src/scenes/s0.js` (prologue), `s1.js` to `s9.js`, `s10.js` (epilogue), `title.js`, helpers in `lib.js` |
| Engine | `src/engine/`: `screen.js` (pictures, depth, softness, eyelids, dust and rain, quality), `director.js` (lines, blinks, prompts, memories), `score.js`, `voice.js`, `audio.js`, `ui.js`, `blink.js` (camera) |
| Pictures | `tools/pictures/`: `people.py` (the faces), `shots.py` (what each picture shows), `paint.py`, `points.py` (where the eye rests, what can be touched), `pack.py` |
| Movement | `tools/pictures/motion.py`, `film.py` |
| Music, voices | `tools/music/cuts.py`, `tools/voice/` |
| Android | `tools/android/`, `.github/workflows/game-apk.yml` |
| Checks | `tools/check-text.mjs`, and in `dev/`: `play`, `look`, `touch`, `blink`, `hear`, `memory`, `title` |
| Design | `docs/prompt.md`, `docs/before-your-eyes.md`, before and after in `docs/compare/` |

**Next, in order of value**

1. Film the other shots. One is done (`4b`, Jesus speaking on the hill). The list and its order are in `tools/pictures/films.py`.
1. Play it on a real mid-range Android phone: frame rate, heat, loudness.
2. Have a person listen to the whole game. Music and voices were only measured.
3. Try the camera blink with real people, with and without glasses.
4. Make the voices again on a paid ElevenLabs plan before selling the game. See `CREDITS.md`.
