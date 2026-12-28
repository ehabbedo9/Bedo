# What was checked on the final version

Everything ran in Chromium with a software renderer, so **no frame rate here says anything about a real phone**.

| Check | Command | Result |
|---|---|---|
| Nine scenes, start to end | `node dev/play.mjs <1..9> <folder>` | 9 of 9 reach the end, 0 errors, 0 requests outside the game |
| Gospel text against the Bible files | `node tools/check-text.mjs` | 69 of 69 lines match exactly |
| Menus by touch, landscape and portrait | `node dev/touch.mjs <folder> 844 390 menus` and `390 844` | 8 of 8 and 8 of 8 |
| Play by touch, landscape | `node dev/touch.mjs <folder> 640 300 play` | 15 of 15 |
| Play by touch, portrait, under a strict content policy | `DIST=… CSP=… node dev/touch.mjs <folder> 360 640 play` | 15 of 15 |
| Real blink through a camera | `node dev/blink.mjs face.y4m 18` | the video blinks about 6 times, the game saw 6. A rendered face, not a person |
| Seven stills | `artifacts/evidence.json` | see `artifacts/final/` |

## Drawing load, the heaviest frame of each scene

| Scene | Triangles | Draw calls |
|---|---|---|
| 1 | 205k | 76 |
| 2 | 247k | 55 |
| 3 | 268k | 29 |
| 4 | 341k | 92 |
| 5 | 208k | 47 |
| 6 | 351k | 75 |
| 7 | 415k | 64 |
| 8 | 391k | 69 |
| 9 | 161k | 17 |

The target was 300k triangles and 150 calls. Scenes 4, 6, 7 and 8 are over on triangles. The count includes the shadow pass, which a slow phone redraws every other frame. Resolution also falls by itself when frames are slow.

Picture memory in the three most crowded scenes (4, 6, 8) is 111 to 117 MB after halving the crowd's pictures, from 207 to 230 MB. The target was 128 MB.

## Scorecard (0 to 3, my own judgement)

| Category | Score | Why |
|---|---|---|
| Art direction | 2 | one clear idea and palette per scene; not every surface is distinct |
| People | 2 | real motion, moving eyes and mouth, simulated cloth; hair and hands still look like a game |
| Challenge | 2 | the eye means something new in each scene; there is no failing |
| Touch points | 2 | clear and labelled |
| World | 2 | photographed places with built sets; the middle distance is sparse in 4 and 5 |
| Materials | 2 | shared linen, wood, stone |
| Light and grading | 3 | |
| Effects | 2 | fire, rain, water, mist |
| Interface | 3 | |
| Performance evidence | 2 | counts and memory, no phone |

Average 2.2. The skill calls 2.3 premium, so by its own rule this is **not there yet**. The people are what holds it back.

## Not checked

- Frame rate, heat and battery on a phone.
- The APK on a device. It builds; nobody has opened it yet.
- iPhone Safari.
- The camera blink with a real person.
