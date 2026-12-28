import bpy,sys,os,addon_utils,importlib
A=os.environ['ASSET_DIR']  # see README.md
bpy.ops.wm.read_factory_settings(use_empty=True)
ext=os.path.join(bpy.utils.user_resource('EXTENSIONS'),'user_default'); os.makedirs(ext,exist_ok=True)
if not os.path.exists(ext+'/mpfb'): os.symlink(A+'/mpfb2/src/mpfb',ext+'/mpfb')
P='bl_ext.user_default.mpfb'
if not addon_utils.check('bl_ext.user_default')[1]:
    try: bpy.context.preferences.extensions.repos
    except Exception as e: print(e)
bpy.ops.preferences.addon_enable(module=P)
def svc(m,k): return getattr(importlib.import_module(P+m),k)
