"""HDRI -> game sky: tone-mapped band (WebP), low-res full sphere, sun-free light probe (HDR) and sun data (JSON)."""
import bpy,sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from hdr import write
A=os.environ['ASSET_DIR']; W=6144; LO,HI=-50,56
def nark(x): return np.clip(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0,1)
def srgb(x): return np.where(x<.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
def save(p,a,q):
    i=bpy.data.images.new('o',a.shape[1],a.shape[0],alpha=False); i.colorspace_settings.name='sRGB'; i.pixels.foreach_set(np.dstack([a,np.ones(a.shape[:2],np.float32)]).astype(np.float32).ravel())
    s=bpy.context.scene.render.image_settings; s.file_format='WEBP'; s.quality=q; s.color_mode='RGB'; i.filepath_raw=p; i.file_format='WEBP'; i.save(quality=q); bpy.data.images.remove(i)
def rs(im,w,h):
    H,WW=im.shape[:2]
    if WW%w==0 and H%h==0: return im.reshape(h,H//h,w,WW//w,3).mean((1,3))
    x=(np.arange(w)+.5)*WW/w-.5; y=(np.arange(h)+.5)*H/h-.5; x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=(x-x0)[None,:,None]; fy=(y-y0)[:,None,None]
    g=lambda yy,xx: im[np.clip(yy,0,H-1)][:,xx%WW]
    return ((g(y0,x0)*(1-fx)+g(y0,x0+1)*fx)*(1-fy)+(g(y0+1,x0)*(1-fx)+g(y0+1,x0+1)*fx)*fy).astype(np.float32)
n=sys.argv[1]; key=float(sys.argv[2]); full=len(sys.argv)>3
i=bpy.data.images.load(f'{A}/hdri/k8/{n}.hdr'); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(h,w,4)[:,:,:3]  # bottom-up rows
s=rs(a,1024,512) if w%1024==0 else rs(a,1024,512); L=s@np.array([.2126,.7152,.0722]); el=((np.arange(512)+.5)/512-.5)*np.pi; dO=(np.cos(el)*(np.pi/512)*(2*np.pi/1024))[:,None]
g=key/np.exp(np.log(L+1e-6).mean()); s=s*g; L=L*g
# sun: pixels far above the sky level
thr=max(6*np.percentile(L[256:],90),4); m=(L>thr); m[:240]=False
E=((s-np.minimum(s,s*(thr/np.maximum(L,1e-6))[:,:,None]))*m[:,:,None]*dO[:,:,None]).sum((0,1)); az=((np.arange(1024)+.5)/1024-.5)*2*np.pi
Y,X=np.nonzero(m); info=dict(sun=None)
if len(X):
    wt=(L-thr)[Y,X]*dO[Y,0]; d=np.array([(np.cos(el[Y])*np.cos(az[X])*wt).sum(),(np.sin(el[Y])*wt).sum(),(np.cos(el[Y])*np.sin(az[X])*wt).sum()]); d/=np.linalg.norm(d); mx=float(E.max()); info=dict(sun=[round(float(v),4) for v in d],color=[round(float(v/mx),3) for v in E],power=round(mx,3))
p=s*np.where(m,thr/np.maximum(L,1e-6),1)[:,:,None]
write(f'{A}/out/sky/{n}.hdr',rs(p.astype(np.float32),256,128)[::-1]); save(f'{A}/out/sky/{n}_lo.webp',srgb(nark(s)),80)
Hh=W//2; b=rs(a*g,W,Hh) if (w,h)!=(W,Hh) else a*g; r0=int((LO+90)/180*Hh); r1=int((HI+90)/180*Hh)
if not full: save(f'{A}/out/sky/{n}.webp',srgb(nark(b[r0:r1])),82)
else: save(f'{A}/out/sky/{n}.webp',srgb(nark(rs(a*g,4096,2048)[int(2048*r0/Hh):int(2048*r1/Hh)])),82)
info.update(v0=round(r0/Hh,5),v1=round(r1/Hh,5)); json.dump(info,open(f'{A}/out/sky/{n}.json','w')); print(n,info,[os.path.getsize(f'{A}/out/sky/{n}{e}') for e in('.webp','_lo.webp','.hdr')])
