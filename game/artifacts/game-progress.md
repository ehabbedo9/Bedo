# شهود النور: progress

**Goal.** A first-person Arabic story about the life of Jesus, for a phone browser or APK. The player is always a witness, never Jesus. The eye is the control.

**State.** Version 2: a prologue, nine scenes and an epilogue play from start to end, with a recorded score and spoken lines.

**Music.** 16 pieces and 7 short stings, 22.7 MB, written and mixed by `tools/music/` from recorded instruments, with a sampled choir, horns, trombones and tuba in the great moments. Each piece names its highest point (`peakAt`), and the scene makes it land on its moment: the first sight, the name of Mary, the raising of the bread. Sources and licences are in `CREDITS.md`.

| Area | Where |
|---|---|
| Scenes | `src/scenes/s0.js` (prologue), `s1.js` to `s9.js`, `s10.js` (epilogue), `title.js`, helpers in `lib.js` |
| Engine | `src/engine/`: stage (camera, light, cast, quality), director (lines, blinks, prompts, memories), film (grade, eyelids, depth of field, light shafts), human, looks (skin, hair, cloth), sky, sets, green, fx, score, voice, audio, blink (camera) |
| Asset builders | `tools/assets/`, `tools/music/`, `tools/voice/` |
| Android | `tools/android/`, `.github/workflows/game-apk.yml` |
| Checks | `tools/check-text.mjs`, and in `dev/`: `play`, `look`, `touch`, `blink`, `hear`, `memory`, `mem`, `title` |
| Design | `docs/prompt.md`, `docs/before-your-eyes.md`, before and after in `docs/compare/` |

**Next, in order of value**

1. Play it on a real mid-range Android phone: frame rate, heat, loudness.
2. Have a person listen to every voice line and every piece of music. They were only measured.
3. Faces in the far crowd, laps of sitting people, bare feet for everyone (soldiers too), small stray hairs at the temples: the parts that still look like a game.
4. Listen for the choir against the violins in the climaxes: by measurement it is the louder of the two.
5. Try the camera blink with real people, with and without glasses.
