# شهود النور: progress

**Goal.** A first-person Arabic story about the life of Jesus, for a phone browser or APK. The player is always a witness, never Jesus. The eye is the control.

**State.** Version 2: a prologue, nine scenes and an epilogue play from start to end, with a recorded score and spoken lines.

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
3. Beards and hair at low resolution, sitting cloth in the crowd: the parts that still look like a game.
4. Try the camera blink with real people, with and without glasses.
