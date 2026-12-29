# Asset builders

These scripts made everything in `public/assets`. They need Python 3.13 with `pip install bpy==5.3.1`.
Set `ASSET_DIR` to a working folder that contains:

- `mpfb2/` - clone of github.com/makehumancommunity/mpfb2
- `packs/hm08-mh_system_CC0/`, `packs/hm08-RP_Viking_set_CC0/` - unzipped from the CC0 release of github.com/Makehuman-2/MH2_Asset_Repository_CCO
- `build/*.bvh` - clips named in `moves.py`, from github.com/una-dinosauria/cmu-mocap
- `hdri/k8/`, `tex/`, `props/` - Poly Haven downloads (CC0): the skies named in `src/scenes`, the surfaces and props named in `set_*.py`, `meadow.py` and `leaf.py`
- `out/` with `sky/` and `sets/` inside

| Script | Makes |
| --- | --- |
| `people.py <name>` | one person from `specs.py`: body, face shapes, folded cloth, hair cards. `<name>_lo` is the crowd version |
| `skins.py` | the shared skin pictures, from the CC0 MakeHuman skins |
| `strands.py` | the picture of hair strands that all hair cards use |
| `garment.py`, `armor.py`, `common.py` | cloth, armour and helpers used by `people.py` |
| `moves.py <clips>` | motion capture retargeted to the game skeleton |
| `sky.py <hdri> <exposure>`, `hdr.py` | panorama, light probe and sun data |
| `meadow.py`, `leaf.py` | grass, flowers, shrubs and olive leaves for `src/engine/green.js` |
| `set_*.py` | one set with its light baked in, using `setlib.py` |

`mem/1.webp` to `9.webp`, the remembered pictures of the epilogue, are real frames of the game: `node dev/mem.mjs <folder> 1 2 …`.
The score has its own rebuild notes at the top of `tools/music/build.py`. The voices: `tools/voice/script.mjs` is the recording script, `cut.py` cuts the takes into lines.
