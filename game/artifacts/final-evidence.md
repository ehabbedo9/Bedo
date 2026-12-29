# What was checked on version 2

Everything ran in Chromium with a software renderer, so **no frame rate here says anything about a real phone**.

| Check | Command | Result |
|---|---|---|
| Prologue, nine scenes, epilogue, start to end | `node dev/play.mjs <0..10> <folder> 844 390` | 11 of 11 reach the end, 0 errors, 0 requests outside the game |
| Gospel text against the Bible files | `node tools/check-text.mjs` | 81 of 81 lines match exactly |
| Menus by touch, landscape and portrait | `node dev/touch.mjs <folder> 844 390 menus`, `390 844` | 8 of 8 and 8 of 8 |
| Play by touch, landscape and portrait | `node dev/touch.mjs <folder> 700 324 play`, `324 700` | 15 of 15 and 15 of 15 |
| Real blink through a camera | `node dev/blink.mjs face.y4m 18` | the video blinks about 6 times, the game saw 6. A rendered face, not a person |
| Sound in real time, from a real tap | `node dev/hear.mjs out.webm 190 'النور'`, also `الشاطئ`, `الفجر` | 0 errors. Scene 5: the music falls to about -34 dB before the eyes open and rises to -13 dB with the first sight. Epilogue: it peaks at -13 to -14 dB. Dawn: silence, then the choir about 9 s after the name of Mary (heard before the last loudness change) |
| Music files | decoded with ffmpeg | 16 pieces and 7 stings, none broken, -16.6 to -23.3 LUFS, true peak at most -1.5 dB |
| The page build under strict page rules | `CSP=... node dev/touch.mjs` | 8 of 8 and 15 of 15 |
| Seven stills | `artifacts/evidence.json` | see `artifacts/final/` |
| Before and after | same moments of version 1 and 2, 1280x720 | `docs/compare/scene1.jpg` to `scene9.jpg` |

## Drawing load, the heaviest frame of each scene (triangles / draw calls), and picture memory on a phone-sized page

| Scene | Version 1 | Version 2 | Pictures, MB |
|---|---|---|---|
| Prologue | new | 101k / 21 | 62 |
| 1 | 205k / 76 | 242k / 79 | 142 |
| 2 | 247k / 55 | 273k / 48 | 105 |
| 3 | 268k / 29 | 298k / 28 | 80 |
| 4 | 341k / 92 | 370k / 81 | 128 |
| 5 | 208k / 47 | 241k / 45 | 101 |
| 6 | 351k / 75 | 347k / 70 | 105 |
| 7 | 415k / 64 | 422k / 63 | 125 |
| 8 | 391k / 69 | 369k / 63 | 125 |
| 9 | 161k / 17 | 165k / 21 | 80 |
| Epilogue | new | 276k / 42 | 133 |

The targets were 300k triangles, 150 calls and 128 MB. Scenes 4, 6, 7 and 8 go over on triangles for some moments, 7 the most (the arrest, with five people in full detail).
The count includes the shadow pass. Resolution falls by itself when frames are slow, and the player can choose Low.

## Not checked

- Frame rate, heat and battery on a phone. The APK on a device.
- iPhone Safari.
- The camera blink with a real person.
- **Nobody has listened to the voices or the music.** Loudness, tuning, clicks, length and words per second were measured.

## Known weak points

- Beard and hair edges go ragged at low resolution, small hairs stray at the temples, and far-off faces are simple.
- In the climaxes the choir measures louder than the violins and covers some of their notes.
- Everyone is barefoot, the soldiers too.
- Voices are made by AI, one voice per person. See `CREDITS.md` before any commercial use.
