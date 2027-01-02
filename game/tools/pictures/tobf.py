# in place: the half-precision numbers of the film model become the kind this processor multiplies fastest
import sys,json,struct,torch,os,numpy as np,time
p=sys.argv[1]; mark=p+'.bf'; f=open(p,'rb'); n=struct.unpack('<Q',f.read(8))[0]; h=json.loads(f.read(n)); f.close(); h.pop('__metadata__',0); base=8+n
done=int(open(mark).read()) if os.path.exists(mark) else 0; mm=np.memmap(p,dtype=np.uint8,mode='r+'); K=sorted(h,key=lambda k:h[k]['data_offsets'][0]); t=time.time(); from collections import Counter; print(Counter(v['dtype'] for v in h.values()))
for i,k in enumerate(K):
    if i<done: continue
    v=h[k]
    if v['dtype']=='F16':
        a,b=v['data_offsets']; x=torch.from_numpy(mm[base+a:base+b]).view(torch.float16); y=x.to(torch.float32).to(torch.bfloat16); x.view(torch.int16).copy_(y.view(torch.int16))
    open(mark,'w').write(str(i+1))
mm.flush(); print('done',len(K),round(time.time()-t))
