# text.py jobs.json : turn every new prompt into numbers once, then leave the memory to the painter
import sys,json,os,hashlib,torch,time
from transformers import Qwen2TokenizerFast,Qwen3ForCausalLM
from diffusers import Flux2KleinPipeline
R=os.environ.get('WORK') or os.path.dirname(os.path.abspath(sys.argv[0])); torch.set_num_threads(4)
def key(p): return hashlib.md5(p.encode()).hexdigest()[:12]
J=json.load(open(sys.argv[1])); P=sorted({j['p'] for j in J if not os.path.exists(f"{R}/emb/{key(j['p'])}.pt")},key=len)
if P:
    t=time.time(); tok=Qwen2TokenizerFast.from_pretrained(R+'/klein/tokenizer'); te=Qwen3ForCausalLM.from_pretrained(R+'/klein/text_encoder',dtype=torch.bfloat16).eval(); print('reader up',round(time.time()-t),flush=True)
    pipe=Flux2KleinPipeline(scheduler=None,vae=None,text_encoder=te,tokenizer=tok,transformer=None,is_distilled=True)
    for p in P:
        t=time.time()
        with torch.inference_mode(): e,_=pipe.encode_prompt(prompt=p,device='cpu',num_images_per_prompt=1,max_sequence_length=512)
        torch.save(e.clone(),f'{R}/emb/{key(p)}.pt'); print(key(p),tuple(e.shape),round(time.time()-t,1),flush=True)
