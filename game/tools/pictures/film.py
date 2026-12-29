# film.py jobs.json : [{img, p, out, w, h, n, seed}] — a still picture and a sentence become a few seconds of film. Four steps, on the processor.
# The frames are drawn by TAEW2.2-Super (github.com/madebyollin/taehv, MIT): seconds instead of minutes. FULL=1 draws them with Wan's own decoder.
import sys,json,os,struct,hashlib,time,torch,numpy as np
from PIL import Image
from diffusers import WanTransformer3DModel,AutoencoderKLWan
from diffusers.loaders.single_file_utils import convert_wan_transformer_to_diffusers
R=os.environ.get('WORK') or os.path.dirname(os.path.abspath(sys.argv[0])); torch.set_num_threads(4); W=R+'/wan/'; bf=torch.bfloat16
key=lambda p: hashlib.md5(p.encode()).hexdigest()[:12]
J=[j for j in json.load(open(sys.argv[1])) if not os.path.exists(j['out'])]
def weights(p):
    f=open(p,'rb'); n=struct.unpack('<Q',f.read(8))[0]; h=json.loads(f.read(n)); f.close(); h.pop('__metadata__',0); mm=np.memmap(p,dtype=np.uint8,mode='c'); o={}
    for k,v in h.items(): a,b=v['data_offsets']; x=torch.from_numpy(mm[8+n+a:8+n+b]); o[k]=(x.view(bf) if v['dtype']=='F16' else x.view(torch.float32).to(bf)).reshape(v['shape'])
    return convert_wan_transformer_to_diffusers(o)
if J:
    t=time.time(); c=WanTransformer3DModel.load_config(W+'transformer')
    with torch.device('meta'): tr=WanTransformer3DModel.from_config(c)
    miss=tr.load_state_dict(weights(W+'turbo/Wan22-Turbo/Wan2_2-TI2V-5B-Turbo_fp16.safetensors'),strict=False,assign=True); print('missing',miss.missing_keys[:4],'extra',miss.unexpected_keys[:4])
    from diffusers.models.transformers.transformer_wan import WanRotaryPosEmbed
    tr.rope=WanRotaryPosEmbed(c['attention_head_dim'],c['patch_size'],c['rope_max_seq_len']); tr.eval(); sys.path.insert(0,R+'/tae'); from taehv import TAEHV; tae=TAEHV(R+'/tae/taew2_2_super.pth').eval().to(memory_format=torch.channels_last); FULL=os.environ.get('FULL')
    va=AutoencoderKLWan.from_pretrained(W+'vae',torch_dtype=torch.float32).eval()
    M=torch.tensor(va.config.latents_mean).view(1,-1,1,1,1); D=torch.tensor(va.config.latents_std).view(1,-1,1,1,1); print('camera up',round(time.time()-t),flush=True)
    for j in J:
        t0=time.time(); w,h,n=j['w'],j['h'],j['n']; g=torch.Generator().manual_seed(j.get('seed',1)); e=torch.load(f"{R}/wemb/{key(j['p'])}.pt"); e=torch.cat([e,e.new_zeros(512-len(e),4096)])[None].to(bf)
        im=Image.open(j['img']).convert('RGB').resize((w,h),Image.LANCZOS); x=torch.from_numpy(np.array(im)).float().permute(2,0,1)[None,:,None]/127.5-1
        with torch.inference_mode():
            with torch.autocast('cpu',bf): z=va.encode(x).latent_dist.mode()
            c0=(z.float()-M)/D; T=(n-1)//4+1; lh,lw=h//16,w//16; x=torch.randn(1,48,T,lh,lw,generator=g); m=torch.ones(1,1,T,lh,lw); m[:,:,0]=0; t1=time.time()
            S=[5*u/(1+4*u) for u in j.get('u',[1,.75,.5,.25])]+[0]
            for i in range(len(S)-1):
                s=S[i]; q=(1-m)*c0+m*x; ts=(m[0,0,:,::2,::2]*s*1000).flatten()[None]
                v=tr(hidden_states=q.to(bf),timestep=ts,encoder_hidden_states=e,return_dict=False)[0].float(); x0=q-s*v; r=S[i+1]
                x=x0 if r==0 else (1-r)*x0+r*torch.randn(x.shape,generator=g)
            z=(1-m)*c0+m*x; t2=time.time()
            with torch.autocast('cpu',bf):
                if FULL: o=(va.decode(z*D+M,return_dict=False)[0][0].float().clamp(-1,1).permute(1,2,3,0)+1)/2
                else: o=tae.decode_video(z.transpose(1,2),parallel=False,show_progress_bar=False)[0].float().permute(0,2,3,1)
        o=(o*255).round().byte().numpy(); os.makedirs(os.path.dirname(j['out']),exist_ok=True); torch.save(z[0].half(),j['out'][:-4]+'.pt')
        import subprocess; subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-c:v','libx264','-crf','10','-preset','veryfast','-pix_fmt','yuv420p',j['out']],input=o.tobytes(),check=True)
        print(os.path.basename(j['out']),o.shape,'see',round(t1-t0),'think',round(t2-t1),'draw',round(time.time()-t2),'s',flush=True)
