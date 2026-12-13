"""Build the deterministic non-overlapping, fraction-enriched holdout."""
import hashlib
import json
from pathlib import Path
import re
from fractions import Fraction
import sys

PARQUET="7dca8d6e41af88ecf82f2b5f36eb5530e083aaaa86ee325f62bd5c31535178c6"
MATH="35dc41080a3680858b27fa7e0533d2d547825316fc5dafe5d316f4ccc5a06132"
SOURCE="https://huggingface.co/datasets/SevenAIGmbH/MATH-lighteval/resolve/0530c78699ea5e8eb5530600900e1f328b48acad/data/test-00000-of-00001.parquet"

def last_box(text):
    prefix=r"\boxed{"
    if prefix not in text:
        return None
    tail=text.rsplit(prefix,1)[1]
    depth=1
    for i,c in enumerate(tail):
        depth+=(c=="{")-(c=="}")
        if not depth:
            return tail[:i].strip()
    return None

def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()

def select(folder):
    import pyarrow.parquet as pq
    root=Path(folder)
    if (hashlib.sha256((root/"unseen.parquet").read_bytes()).hexdigest()!=PARQUET
         or hashlib.sha256((root/"math500.jsonl").read_bytes()).hexdigest()!=MATH):
        raise ValueError("Revision mismatch")
    dataset=pq.ParquetFile(root/"unseen.parquet").read(use_threads=False).to_pylist()
    dev={json.loads(l)["problem"] for l in (root/"math500.jsonl").read_text().splitlines()}
    assert len(dataset)==5000 and len(dev)==500 and dev.issubset({x["problem"] for x in dataset})
    canonical=lambda s: "".join(s.split())
    excluded={canonical(p) for p in dev}
    rows=[]
    for i,r in enumerate(dataset):
        q=r["problem"]
        if canonical(q) in excluded:
            continue
        a=last_box(r["solution"])
        if not a:
            continue
        value = re.sub(r"\\[dt]?frac\{(-?\d+)\}\{(\d+)\}",r"\1/\2",a)
        if not re.fullmatch(r"[+-]?[0-9]{1,12}(?:/[0-9]{1,12}|[.][0-9]{1,12})?",value):
            continue
        if Fraction(value).denominator==1:
            continue
        rows.append(dict(index=i,problem=q,sha256=sha(q),gold=a,level=r["level"],subject=r["type"]))
    ordered=sorted(rows,key=lambda x:sha("BB-20261213|"+x["problem"]))
    selected=ordered[:256]
    assert len(selected)==len(set(canonical(r["problem"]) for r in selected))==256
    return selected,len(rows)

if __name__=="__main__":
    records,total=select(sys.argv[1])
    root=Path(sys.argv[2]);root.mkdir(exist_ok=True,parents=True)
    (root/"prompts.json").write_text(json.dumps([{k:r[k] for k in ("index","problem","sha256")} for r in records],ensure_ascii=False))
    (root/"gold.json").write_text(json.dumps([{k:v for k,v in r.items() if k!="problem"} for r in records],ensure_ascii=False))
    print("eligible",total,"selected",len(records))
