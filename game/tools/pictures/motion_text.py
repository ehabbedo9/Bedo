import sys,os,hashlib,torch,time; sys.path.insert(0,sys.argv[1]); R=os.environ.get('WORK') or os.path.dirname(os.path.abspath(sys.argv[0]))
from transformers import AutoTokenizer,UMT5EncoderModel
from motion import MOTION
torch.set_num_threads(4); key=lambda p: hashlib.md5(p.encode()).hexdigest()[:12]; os.makedirs(R+'/wemb',exist_ok=True)
P=sorted({p for v in MOTION.values() for p in v.values()}); P=[p for p in P if not os.path.exists(f'{R}/wemb/{key(p)}.pt')]; print(len(P),flush=True)
tok=AutoTokenizer.from_pretrained(R+'/wan/tokenizer'); te=UMT5EncoderModel.from_pretrained(R+'/wan/text_encoder',dtype=torch.bfloat16).eval(); print('up',flush=True); t=time.time()
for p in P:
    x=tok([p],padding='max_length',max_length=512,truncation=True,return_attention_mask=True,return_tensors='pt'); n=int(x.attention_mask.sum())
    with torch.inference_mode(): e=te(x.input_ids[:,:n],x.attention_mask[:,:n]).last_hidden_state
    torch.save(e[0].clone(),f'{R}/wemb/{key(p)}.pt')
print('done',round(time.time()-t),flush=True)
