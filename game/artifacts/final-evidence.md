# What was checked on version 2

Everything ran in Chromium with a software renderer, so **no frame rate here says anything about a real phone**.

| Check | Command | Result |
|---|---|---|
| Prologue, nine scenes, epilogue, start to end | `node dev/play.mjs <0..10> <folder> 844 390` | 11 of 11 reach the end, 0 errors, 0 requests outside the game |
| Gospel text against the Bible files | `node tools/check-text.mjs` | 81 of 81 lines match exactly |
| Menus by touch, landscape and portrait | `node dev/touch.mjs <folder> 844 390 menus`, `390 844` | 8 of 8 and 8 of 8 |
| Play by touch, landscape and portrait | `node dev/touch.mjs <folder> 700 324 play`, `324 700` | 15 of 15 and 15 of 15 |
| Real blink through a camera | `node dev/blink.mjs face.y4m 18` | the video blinks about 6 times, the game saw 6. A rendered face, not a person |
| Sound in real time, from a real tap | `node dev/hear.mjs out.webm 110` | music, voices and narrated cards start; 0 errors |
| Seven stills | `artifacts/evidence.json` | see `artifacts/final/` |
| Before and after | same moments of version 1 and 2, 1280x720 | `docs/compare/scene1.jpg` to `scene9.jpg` |

## Drawing load, the heaviest frame of each scene (triangles / draw calls), and picture memory on a phone-sized page

| Scene | Version 1 | Version 2 | Pictures, MB |
|---|---|---|---|
| Prologue | new | 100k / 21 | 62 |
| 1 | 205k / 76 | 240k / 79 | 103 |
| 2 | 247k / 55 | 300k / 57 | 105 |
| 3 | 268k / 29 | 288k / 28 | 80 |
| 4 | 341k / 92 | 367k / 81 | 128 |
| 5 | 208k / 47 | 242k / 47 | not measured |
| 6 | 351k / 75 | 335k / 70 | 105 |
| 7 | 415k / 64 | 413k / 63 | 103 |
| 8 | 391k / 69 | 366k / 63 | 129 |
| 9 | 161k / 17 | 160k / 21 | 46 |
| Epilogue | new | 294k / 44 | 121 |

The targets were 300k triangles, 150 calls and 128 MB. Scenes 4, 6, 7 and 8 go over on triangles for some moments, 7 the most (the arrest, with five people in full detail).
The count includes the shadow pass. Resolution falls by itself when frames are slow, and the player can choose Low.

## Not checked

- Frame rate, heat and battery on a phone. The APK on a device.
- iPhone Safari.
- The camera blink with a real person.
- **Nobody has listened to the voices or the music.** Loudness, tuning, clicks, length and words per second were measured.

## Known weak points

- Beard and hair edges go soft or ragged at low resolution. The laps of people sitting in the crowd have rough folds.
- Everyone is barefoot, the soldiers too.
- Voices are made by AI, one voice per person. See `CREDITS.md` before any commercial use.
