# Character build

`build.py` generates `public/assets/man.glb` with Blender (`pip install bpy==5.3.1`, Python 3.13).

Set `ASSET_DIR` to a folder containing:
- `mpfb2/` - clone of github.com/makehumancommunity/mpfb2
- `packs/hm08-mh_system_CC0/`, `packs/hm08-RP_Viking_set_CC0/` - unzipped from the CC0 release of
  github.com/Makehuman-2/MH2_Asset_Repository_CCO
- `build/07_04.bvh`, `build/23_03.bvh` - from github.com/una-dinosauria/cmu-mocap
- an empty `out/`
