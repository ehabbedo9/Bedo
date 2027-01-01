# مُهرة الأحلام (Dream Foal)

A dreamy endless runner for phone and computer browsers. Original hero, worlds, art and music; the genre is the
one-button-jump, one-button-dash runner. No build step: serve this folder and open `index.html`.

    cd dream && python3 -m http.server 8123

- Left half of the screen or Space: jump (hold for higher). Right half or Right arrow: dash, which breaks crystals. P: pause.
- Six forms and six worlds. Each form has its own version of the same theme; the change lands on a bar line.
- A director starts one of 14 surprises a few seconds after the last one ends; mystery orbs and power cards come on top.

## Files

- `js/engine.js` WebGL2 painter, `js/game.js` the run, `js/sound.js` music and sounds, `js/ui.js` screens, `js/data.js` words, cards, costs
- `art/` painted sheets and `map.json` (where each piece sits), `music/` six loops (62 s, with 0.25 s of overlap at each end)
- `tools/` how the art was described and packed, and how the music was written and rendered

## Credits

- Pictures: generated for this game with an image model from the descriptions in `tools/art.py`
- Music: written for this game in `tools/music.py`; some instruments are from the FluidR3 GM sound bank (MIT licence)
- Font: Marhey, SIL Open Font License (`art/marhey-LICENSE.txt`)
