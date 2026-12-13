"""Generate the fixed target-free prompts. Output stays on the experiment host."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import time

import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer

INSTRUCTION = r"Solve the problem with a detailed justification. Put only the final answer inside \boxed{}."
sha=lambda payload:hashlib.sha256(payload).hexdigest()

def run():
    p=argparse.ArgumentParser()
    p.add_argument("--model",type=Path,required=True)
    p.add_argument("--prompts",type=Path,default=Path("prompts.json"))
    p.add_argument("--batch",type=int,choices=[8,16],default=16)
    p.add_argument("--output",type=Path,default=Path("generations.jsonl"))
    args=p.parse_args()
    items=json.loads(args.prompts.read_bytes())
    assert len(items)==256
    assert all(set(x)=={"problem","index","sha256"} and sha(x["problem"].encode())==x["sha256"] for x in items)
    assert sha(args.prompts.read_bytes())=="7e30df1c78f658589028318392a907aefe9afc78a29cc2087dd87211c5daaf41"
    torch.manual_seed(20261213)
    torch.set_num_threads(2)
    assert torch.cuda.device_count()==1
    t0=time.monotonic()
    opts=dict(local_files_only=True,trust_remote_code=False)
    tok=AutoTokenizer.from_pretrained(str(args.model),padding_side="left",**opts)
    if tok.pad_token_id is None:
        tok.pad_token=tok.eos_token
    model=AutoModelForCausalLM.from_pretrained(str(args.model),dtype=torch.bfloat16,device_map={"":"cuda:0"},
            attn_implementation="sdpa",use_safetensors=True,**opts).eval()
    print(json.dumps(dict(source="Qwen3-8B",torch=torch.__version__,transformers=transformers.__version__,
              device=torch.cuda.get_device_name(),gpu=os.getenv("CUDA_VISIBLE_DEVICES"),batch=args.batch,
              prompt_sha256=sha(args.prompts.read_bytes()),instruction=INSTRUCTION,
              pad_token_id=tok.pad_token_id,seconds_load=time.monotonic()-t0)),flush=True)
    eos=model.generation_config.eos_token_id
    eos={eos} if isinstance(eos,int) else set(eos)
    config=transformers.GenerationConfig(do_sample=False,num_beams=1,max_new_tokens=1024,use_cache=True,
           eos_token_id=sorted(eos),pad_token_id=tok.pad_token_id,bos_token_id=tok.bos_token_id)
    saved=0
    with args.output.open("x") as stream,torch.inference_mode():
        for i in range(0,len(items),args.batch):
            batch=items[i:i+args.batch]
            prompts=[tok.apply_chat_template([{"role":"user","content":r["problem"]+"\n\n"+INSTRUCTION}],
                  tokenize=False,add_generation_prompt=True,enable_thinking=False) for r in batch]
            tokens=tok(prompts,return_tensors="pt",padding=True,add_special_tokens=False).to("cuda:0")
            start=time.monotonic()
            generated=model.generate(**tokens,generation_config=config)[:,tokens["input_ids"].shape[1]:].tolist()
            seconds=time.monotonic()-start
            for item,ids in zip(batch,generated):
                stop=next((j for j,x in enumerate(ids) if x in eos),None)
                actual=ids if stop is None else ids[:stop]
                response=tok.decode(actual,skip_special_tokens=True)
                stream.write(json.dumps(dict(index=item["index"],sha256=item["sha256"],model="Qwen3-8B",
                    response=response,finish="limit" if stop is None else "stop",tokens=len(actual),
                    response_sha256=sha(response.encode())),ensure_ascii=False)+"\n")
                saved+=1
            stream.flush()
            print(json.dumps(dict(done=saved,elapsed=time.monotonic()-t0,batch_seconds=seconds,
                peak_gb=torch.cuda.max_memory_allocated()/1e9)),flush=True)
    print("COMPLETE",saved,sha(args.output.read_bytes()),flush=True)

if __name__=="__main__":run()
