import numpy as np
def read(p):
    b=open(p,'rb').read(); i=b.index(b'\n\n')+2; j=b.index(b'\n',i); r=b[i:j].split(); h,w=int(r[1]),int(r[3]); a=np.frombuffer(b,np.uint8,offset=j+1); o=np.empty((h,w,4),np.uint8); k=0
    for y in range(h):
        assert a[k]==2 and a[k+1]==2; k+=4
        for c in range(4):
            x=0
            while x<w:
                n=int(a[k]); k+=1
                if n>128: n-=128; o[y,x:x+n,c]=a[k]; k+=1
                else: o[y,x:x+n,c]=a[k:k+n]; k+=n
                x+=n
    e=o[:,:,3].astype(np.float32); f=np.ldexp(1.0,(e-136).astype(int)).astype(np.float32); return o[:,:,:3]*f[:,:,None]
def write(p,im):
    h,w,_=im.shape; m=im.max(2); e=np.where(m>1e-32,np.ceil(np.log2(np.maximum(m,1e-32)*1.0001)),-128).astype(int); s=np.where(m>1e-32,256/np.exp2(e),0)
    o=np.dstack([np.clip(im*s[:,:,None],0,255).astype(np.uint8),(e+128).clip(0,255).astype(np.uint8)])
    with open(p,'wb') as f:
        f.write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n'%(h,w))
        for y in range(h):
            f.write(bytes([2,2,w>>8,w&255]))
            for c in range(4):
                r=o[y,:,c]; x=0
                while x<w:
                    n=1
                    while x+n<w and n<127 and r[x+n]==r[x]: n+=1
                    if n>3: f.write(bytes([128+n,int(r[x])])); x+=n
                    else:
                        st=x
                        while x<w and x-st<128 and not(x+3<w and r[x]==r[x+1]==r[x+2]==r[x+3]): x+=1
                        f.write(bytes([x-st])+r[st:x].tobytes())
def down(im,n):
    h,w,_=im.shape; return im[:h//n*n,:w//n*n].reshape(h//n,n,w//n,n,3).mean((1,3))
def aces(x):
    M=np.array([[.59719,.35458,.04823],[.076,.90834,.01566],[.0284,.13383,.83777]]); N=np.array([[1.60475,-.53108,-.07367],[-.10208,1.10813,-.00605],[-.00327,-.07276,1.07602]])
    x=x/.6@M.T; x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081); x=np.clip(x@N.T,0,1); return np.where(x<.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
