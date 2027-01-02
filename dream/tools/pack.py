import sys,numpy as np,json; from PIL import Image; from scipy import ndimage as nd
from concurrent.futures import ProcessPoolExecutor as PX
D='../art/'
def sv(im,n,q=84): im.save(D+n+'.webp',quality=q,method=4,alpha_quality=90)
def split(a,cols,rows,cw,ch): # give every connected piece of paint to the cell that holds most of it
    al=a[...,3]; L,n=nd.label(al>70,np.ones((3,3))); idx=nd.distance_transform_edt(L==0,return_distances=False,return_indices=True); full=L[idx[0],idx[1]]; yy,xx=np.indices(al.shape); cell=(yy//ch)*cols+np.minimum(xx//cw,cols-1)
    own=np.zeros(n+1,int); cnt=np.zeros((n+1,cols*rows)); np.add.at(cnt,(full.ravel(),cell.ravel()),(al.ravel()>70)); own=cnt.argmax(1); return own[full]
def job(n):
    im=Image.open(f'gen/{n}.png').convert('RGBA'); a=np.array(im); a[a[...,3]<10]=0
    if n=='i2':
        q=a[:544,1280:,3].astype(float); a[:544,1280:,3]=np.where(q<150,q*np.clip((q-40)/110,0,1)**1.3,q).astype(np.uint8)
    if n in('b3','b5','b8','b9','b10'):
        q=a[...,3].astype(float); lo,hi=(150,225) if n=='b5' else (165,235); a[...,3]=(255*np.clip((q-lo)/(hi-lo),0,1)).astype(np.uint8); a[a[...,3]==0]=0
    if n[0]=='b':
        L,c=nd.label(a[...,3]>40); z=nd.sum(np.ones(L.shape),L,np.arange(c+1)); a[z[L]<160]=np.where((a[...,3]>40)[...,None],0,a)[z[L]<160]
        C=split(a,4,2,512,576); P=36; o=np.zeros((1152,4*(512+2*P),4),np.uint8); fr=[]
        for f in range(8):
            X,Y=f%4*512,f//4*576; x0,x1=max(0,X-P),min(2048,X+512+P); c=a[Y:Y+576,x0:x1].copy(); c[C[Y:Y+576,x0:x1]!=f]=0; ox=f%4*(512+2*P)+(x0-(X-P)); o[Y:Y+576,ox:ox+x1-x0]=c; m=c[...,3]>60; ys=np.where(m.sum(1)>2)[0]; xs=np.where(m.sum(0)>2)[0]; fr.append([int(xs[0]+x0-X+P),int(ys[0]),int(xs[-1]+x0-X+P),int(ys[-1])])
        fx=Image.fromarray(o); fx=fx.convert('RGBa').resize((1636,806),Image.LANCZOS).convert('RGBA'); sv(fx,n,88); return n,fr
    if n[0]=='g':
        al=a[...,3]; xs=np.where((al>60).sum(0)>6)[0]; x0,x1=int(xs[0]),int(xs[-1]); deck=int(np.where((al[:,x0:x1]>215).mean(1)>.9)[0][0]); ys=np.where((al>40).sum(1)>2)[0]; y0,y1=max(0,int(ys[0])-2),int(ys[-1])+3; sv(im.crop((x0,y0,x1,y1)),n); return n,dict(w=x1-x0,h=y1-y0,deck=deck-y0)
    C=split(a,3,2,640,544); out=[]; ims=[]
    for k in range(6):
        c=a.copy(); c[C!=k]=0; m=c[...,3]>24; ys=np.where(m.sum(1)>1)[0]; xs=np.where(m.sum(0)>1)[0]; ims.append(c[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1])
    W=max(sum(i.shape[1]+12 for i in ims[r*3:r*3+3]) for r in(0,1)); H=[max(i.shape[0] for i in ims[r*3:r*3+3])+12 for r in(0,1)]; o=np.zeros((sum(H),W,4),np.uint8)
    for r in(0,1):
        x=6
        for i in ims[r*3:r*3+3]: y=6+(H[0] if r else 0); o[y:y+i.shape[0],x:x+i.shape[1]]=i; out.append([x,y,i.shape[1],i.shape[0]]); x+=i.shape[1]+12
    sv(Image.fromarray(o),n); return n,[o.shape[1],o.shape[0]]+out
if __name__=='__main__':
    with PX(4) as ex: M=dict(ex.map(job,sys.argv[1:] or [f'{c}{w}' for w in range(1,7) for c in 'go']+['b%d'%b for b in range(1,11)]+['i1','i2','i3']))
    if sys.argv[1:]: M={**json.load(open(D+'map.json')),**M}
    json.dump(M,open(D+'map.json','w'),separators=(',',':'))
    for k,v in M.items(): print(k,v)
