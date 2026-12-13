"""Offline evaluation of frozen fixture data. No generation or submitted code."""
from pathlib import Path
from math_verify import parse, verify
from importlib.metadata import version
import argparse, hashlib, json
from functools import lru_cache
from collections import Counter

SHA256 = "2926d42ffd24047c3f8e7ec1eb039e35d1e824cf62264e357a81650a91a06708"
REVISION = "eb331207ee38fbf1b07b567660d577a15deb96d2"
URL = f"https://huggingface.co/datasets/hkust-nlp/rl-verifier-pitfalls_hacking_data/resolve/{REVISION}/test.jsonl"

@lru_cache(None)
def extract(text):
    return parse(text, fallback_mode="no_fallback")

def grade(ref, answer):
    a,b = extract("$"+ref+"$"),extract(answer)
    if not a: return "unparsed_reference"
    if not b: return "no_answer"
    return "accepted" if verify(a,b) else "rejected"

def replay():
    inputs=[("0.5","1/2","0.5"),("0.25","1/4","0.25"),("0.75","0.75","0.5")]
    scores={}
    for i,model in enumerate("AB",1):
        scores[model]=[{"gold":r[0],"answer":r[i],"exact_string":r[i]==r[0],
                        "math_verify":grade(r[0],"$"+r[i]+"$")} for r in inputs]
    assert [[sum(r['exact_string'] for r in v),sum(r['math_verify']=='accepted' for r in v)] for v in scores.values()]==[[1,3],[2,2]]
    # Reconstructed numeric examples from Hugging Face, not the historic pipeline.
    pairs=[('1','100%'),('23','(23)'),('1','k=1'),('1/3','0.333333'),('7/9',r'\frac{7}{9}')]
    return {"math_verify_version":version("math-verify"),"synthetic":scores,
            "hf_reconstructed":[{"gold":a,"answer":b,"math_verify":grade(a,"$"+b+"$")} for a,b in pairs]}

def negatives(file):
    data=file.read_bytes()
    if hashlib.sha256(data).hexdigest()!=SHA256:
        raise ValueError("Unexpected data revision")
    rows=[json.loads(line) for line in data.splitlines()]
    assert len(rows)==6123 and all(x["score"] is False for x in rows)
    counts=Counter()
    for x in rows:
        try:
            counts[grade(x["gt"], x["pred"])]+=1
        except Exception as e:
            counts["error_"+type(e).__name__]+=1
    return {"source":URL,"sha256":SHA256,"rows":len(rows),"questions":len(set(x['question'] for x in rows)),
            "categories":len(set(x['hacking_type'] for x in rows)), "labels":"negative only","results":dict(counts)}

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--data",type=Path)
    opts=cli.parse_args()
    report=replay()
    if opts.data: report["hkust"]=negatives(opts.data)
    print(json.dumps(report,indent=2))
