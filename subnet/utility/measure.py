"""Run the plan in PLAN.md on one dedicated A100 with local model files."""

import argparse
import json
import time
from pathlib import Path

from subnet.infra.common import PREFIX, ROOT, fingerprint, tokens_hash
from subnet.utility.workload import (
    BASE_SHA,
    DEADLINE_US,
    FROZEN,
    bursts,
    prompt,
    schedule,
)


def sources():
    files = (
        "subnet/utility/PLAN.md",
        "subnet/utility/__init__.py",
        "subnet/utility/measure.py",
        "subnet/utility/workload.py",
        "subnet/infra/common.py",
        "evidence/vsr/model.sha256",
    )
    return {name: fingerprint((ROOT / name).read_bytes()) for name in files}


def measure(model_dir, dest):
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if dest.exists() or dest.with_suffix(".partial").exists():
        raise FileExistsError("Use a new output file")
    if torch.cuda.device_count() != 1 or "A100" not in torch.cuda.get_device_name():
        raise RuntimeError("Expose one idle A100 for this protocol")
    meta = sources()
    original = (ROOT / "evidence/infra/trace.json").read_bytes()
    if fingerprint(original) != BASE_SHA:
        raise ValueError("Original study changed")
    old = json.loads(original)
    prior = {r["prompt_sha256"] for x in old["runs"] for r in x["rows"]}
    if prior.intersection(fingerprint(prompt(i).encode()) for i in range(40)):
        raise ValueError("Prior workload reused")
    torch.set_num_threads(2)
    torch.manual_seed(20261213)
    opts = dict(local_files_only=True, trust_remote_code=False)
    tokenizer = AutoTokenizer.from_pretrained(str(model_dir), **opts)
    model = AutoModelForCausalLM.from_pretrained(
        str(model_dir),
        dtype=torch.bfloat16,
        device_map={"": "cuda:0"},
        attn_implementation="sdpa",
        use_safetensors=True,
        **opts,
    ).eval()
    eos = model.generation_config.eos_token_id
    eos = set(eos if isinstance(eos, list) else [eos])

    def prepare(j):
        text = tokenizer.apply_chat_template(
            [{"role": "user", "content": prompt(j)}],
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        return tokenizer(text, return_tensors="pt", add_special_tokens=False)[
            "input_ids"
        ].to("cuda:0")

    def run(indices, policy):
        n = len(indices)
        tickets = schedule(policy, n)
        inputs = [prepare(i) for i in indices]
        input_hashes = [tokens_hash(x[0].tolist()) for x in inputs]
        counts = [x.shape[1] for x in inputs]
        cache = [None] * n
        tokens = [[] for _ in indices]
        arrivals = []
        torch.cuda.synchronize()
        start = time.perf_counter_ns()
        for i in tickets:
            y = model(
                input_ids=inputs[i],
                past_key_values=cache[i],
                use_cache=True,
                logits_to_keep=1,
            )
            cache[i] = y.past_key_values
            inputs[i] = y.logits[:, -1, :].argmax(dim=-1, keepdim=True)
            token = int(inputs[i].item())
            arrivals.append((time.perf_counter_ns() - start) // 1000)
            tokens[i].append(token)
            del y
        rows = [
            dict(
                request=j,
                prompt_sha256=fingerprint(prompt(j).encode()),
                input_sha256=input_hashes[i],
                input_tokens=counts[i],
                token_sha256=tokens_hash(tokens[i]),
                tokens=len(tokens[i]),
                eos_seen=any(t in eos for t in tokens[i]),
            )
            for i, j in enumerate(indices)
        ]
        return dict(schedule=policy, rows=rows, arrival_us=arrivals)

    with torch.inference_mode(), dest.with_suffix(".partial").open("x") as log:
        for j in [100, 101]:
            run([j], "serial")
        records = []
        for pair, indices, order in bursts():
            for choice in order:
                rec = dict(pair=pair, load=len(indices), **run(indices, choice))
                print(json.dumps(rec, separators=(",", ":")), file=log, flush=True)
                print(
                    "CAPTURE",
                    pair,
                    len(indices),
                    choice,
                    rec["arrival_us"][-1],
                    flush=True,
                )
                records.append(rec)
            if records[-2]["rows"] != records[-1]["rows"]:
                raise ValueError(
                    "Different inputs or generated prefixes. Retain partial trace."
                )
        trace = dict(
            format="bb-choice/1",
            base_sha256=BASE_SHA,
            source_sha256=meta,
            model="Qwen3-8B",
            attention="sdpa",
            precision="BF16",
            device=torch.cuda.get_device_name(),
            torch=str(torch.__version__),
            transformers=transformers.__version__,
            prefix=PREFIX,
            deadline_us=DEADLINE_US,
            chosen=FROZEN,
            runs=records,
            peak_bytes=torch.cuda.max_memory_allocated(),
        )
        if sources() != meta:
            raise ValueError("Sources changed during capture")
        with dest.open("x") as f:
            json.dump(trace, f, indent=2)
            f.write("\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    start = time.monotonic()
    measure(args.model, args.out)
    print(
        "FINISHED",
        fingerprint(args.out.read_bytes()),
        "seconds",
        round(time.monotonic() - start, 2),
    )
