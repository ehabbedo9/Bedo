# شهود النور: progress

**Goal.** A first-person Arabic story game about the life of Jesus, in nine scenes, for a phone browser or APK. The player is always a witness, never Jesus. The eye is the control.

**State.** All nine scenes play from start to end. The APK builds on GitHub.

| Area | Where |
|---|---|
| Scenes | `src/scenes/s1.js` to `s9.js`, helpers in `lib.js` |
| Engine | `src/engine/`: stage (camera, light, cast), director (lines, blinks, prompts), human, beard, sky, sets, fx, film (post), audio, blink (camera) |
| Asset builders | `tools/assets/` |
| Android | `tools/android/`, `.github/workflows/game-apk.yml` |
| Checks | `tools/check-text.mjs`, `dev/play.mjs`, `dev/touch.mjs`, `dev/blink.mjs` |
| Design | `docs/prompt.md`, `docs/before-your-eyes.md` |

**Next, in order of value**

1. Measure frame rate on a real mid-range Android phone.
2. Better hair and hands: they are the parts that still look like a game and not a film.
3. Recorded Arabic voices. Lines are text only now.
4. Try the camera blink with real people, with and without glasses.
