# paint.py jobs.json : [{out,p,w,h,seed,refs:[paths],steps}]
import sys,json,os,hashlib,torch,time
from PIL import Image
from diffusers import Flux2KleinPipeline,Flux2Transformer2DModel,AutoencoderKLFlux2,FlowMatchEulerDiscreteScheduler
R=os.environ.get('WORK') or os.path.dirname(os.path.abspath(sys.argv[0])); torch.set_num_threads(4); K=R+'/klein/'
key=lambda p: hashlib.md5(p.encode()).hexdigest()[:12]
J=[j for j in json.load(open(sys.argv[1])) if not os.path.exists(j['out'])]
if J:
    t=time.time(); tr=Flux2Transformer2DModel.from_pretrained(K+'transformer',torch_dtype=torch.bfloat16).eval(); va=AutoencoderKLFlux2.from_pretrained(K+'vae',torch_dtype=torch.float32).eval()
    pipe=Flux2KleinPipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(K+'scheduler'),vae=va,text_encoder=None,tokenizer=None,transformer=tr,is_distilled=True); pipe.set_progress_bar_config(disable=True); print('painter up',round(time.time()-t),flush=True)
    for j in J:
        t=time.time(); e=torch.load(f"{R}/emb/{key(j['p'])}.pt"); refs=[Image.open(r).convert('RGB') for r in j.get('refs',[])] or None
        with torch.inference_mode(), torch.autocast('cpu',torch.bfloat16): im=pipe(image=refs,prompt_embeds=e,height=j['h'],width=j['w'],num_inference_steps=j.get('steps',4),guidance_scale=1.0,generator=torch.Generator('cpu').manual_seed(j.get('seed',1))).images[0]
        os.makedirs(os.path.dirname(j['out']),exist_ok=True); im.save(j['out']); print(os.path.basename(j['out']),im.size,round(time.time()-t,1),'s',flush=True)
