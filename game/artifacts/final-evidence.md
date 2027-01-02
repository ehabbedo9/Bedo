# What was checked on version 3

Everything ran in Chromium with a software renderer, so **no frame rate here says anything about a real phone**.

| Check | Command | Result |
|---|---|---|
| Prologue, nine scenes, epilogue, start to end | `node dev/play.mjs <0..10> <folder> 960 540` | 11 of 11 reach the end, 0 errors, 0 requests outside the game |
| Gospel text against the Bible files | `node tools/check-text.mjs` | 82 of 82 lines match exactly |
| Menus by touch, landscape and upright | `node dev/touch.mjs <folder> 844 390 menus`, `390 844` | 8 of 8 and 8 of 8 |
| Play by touch, landscape and upright | `node dev/touch.mjs <folder> 700 324 play`, `324 700` | 15 of 15 and 15 of 15 |
| Real blink through a camera | `node dev/blink.mjs face.y4m 18` | the video blinks about 6 times, the game saw 6. A rendered face, not a person |
| Sound in real time, from a real tap | `node dev/hear.mjs out.webm 100 'الجبل'`, also `البستان` | 100 s of each: 0 errors, the sound is running all the way, scene 4 -31 to -16 dB, scene 7 -32 to -16 dB |
| Every picture, as the game shows it | `node dev/look.mjs <folder> 960 540 all`, `390 844 all` | 87 of 87 looked at by eye in both orientations |
| Moving shot | `node dev/clip.mjs <folder> 844 390 2 4b s` | plays, and goes back into its picture without two faces on top of each other |
| Before and after | same moment of version 2 (left) and 3 (right) | `docs/compare/scene1.jpg` to `scene9.jpg` |

Stills from the game: `artifacts/final/`.

## Drawing load and picture memory on a phone-sized page

| Part | Version 2: triangles / draw calls | Version 2: pictures, MB | Version 3: pictures, MB |
|---|---|---|---|
| Prologue | 101k / 21 | 62 | 10 |
| 1 | 242k / 79 | 142 | 59 |
| 2 | 273k / 48 | 105 | 54 |
| 3 | 298k / 28 | 80 | 39 |
| 4 | 370k / 81 | 128 | 49 |
| 5 | 241k / 45 | 101 | 25 |
| 6 | 347k / 70 | 105 | 54 |
| 7 | 422k / 63 | 125 | 59 |
| 8 | 369k / 63 | 125 | 44 |
| 9 | 165k / 21 | 80 | 34 |
| Epilogue | 276k / 42 | 133 | 83 |

Version 3 draws one picture over the whole screen, one more during a dissolve, and the dust. There are no 3D figures to draw.
The moving shot in scene 4 also needs the phone's video decoder. That is not in the table.

## Not checked

- Frame rate, heat and battery on a phone. The APK on a device.
- iPhone Safari, the moving shot there above all. If it cannot play, the picture stays.
- The camera blink with a real person.
- **Nobody has listened to the voices or the music.** Loudness, clicks and length were measured.

## Known weak points

- Only one shot moves (Jesus speaking on the hill). The other 86 are pictures with depth.
- The lips in the moving shot do not follow the words, and may go on for up to four seconds after a sentence while he returns to his first pose.
- The player looks around inside a picture and does not walk freely.
- Pictures and voices are made by AI. See `CREDITS.md` before any commercial use.
