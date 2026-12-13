"""Measure an already-present Qwen3-8B checkpoint on one idle GPU.

Usage: python3 -m subnet.infra.capture --model <checkpoint> --out <new trace.json>
"""

import argparse
import json
import time
from pathlib import Path

from .common import (
    PREFIX,
    RELEASES,
    ROOT,
    SCHEDULES,
    SIZE,
    fingerprint,
    median8,
    policy_order,
    prompt,
    tokens_hash,
)


def capture(model_dir, dest):
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if dest.exists() or dest.with_suffix(".partial").exists():
        raise FileExistsError("Choose a new measurement directory")
    assert torch.cuda.device_count() == 1 and "A100" in torch.cuda.get_device_name()
    torch.set_num_threads(2)
    torch.manual_seed(20261213)
    opts = dict(local_files_only=True, trust_remote_code=False)
    tok = AutoTokenizer.from_pretrained(str(model_dir), **opts)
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
        text = tok.apply_chat_template(
            [{"role": "user", "content": prompt(j)}],
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        return tok(text, return_tensors="pt", add_special_tokens=False)["input_ids"].to(
            "cuda:0"
        )

    def measure(indices, mode):
        # Request release is shared by the entire group and includes waiting
        # behind other requests. Tokenization is intentionally out of scope.
        xs = [prepare(j) for j in indices]
        hashes = [tokens_hash(x[0].tolist()) for x in xs]
        n = len(xs)
        kv = [None] * n
        tokens = [[] for _ in indices]
        ttf = [None] * n
        done = [None] * n
        if mode == "serial":
            order = [i for i in range(n) for _ in range(PREFIX)]
        else:
            order = list(range(n)) * PREFIX
        torch.cuda.synchronize()
        release = time.perf_counter_ns()
        for i in order:
            prediction = model(
                input_ids=xs[i], past_key_values=kv[i], use_cache=True, logits_to_keep=1
            )
            kv[i] = prediction.past_key_values
            xs[i] = prediction.logits[:, -1, :].argmax(dim=-1, keepdim=True)
            token = int(xs[i].item())  # host observes the selected token
            now = (time.perf_counter_ns() - release) // 1000
            if not tokens[i]:
                ttf[i] = now
            tokens[i].append(token)
            done[i] = now
            del prediction
        return [
            dict(
                request=j,
                prompt_sha256=fingerprint(prompt(j).encode()),
                input_sha256=hashes[i],
                tokens=len(tokens[i]),
                eos_seen=any(x in eos for x in tokens[i]),
                token_sha256=tokens_hash(tokens[i]),
                first_us=ttf[i],
                end_us=done[i],
            )
            for i, j in enumerate(indices)
        ]

    with torch.inference_mode(), dest.with_suffix(".partial").open("x") as log:

        def record(event):
            data = json.dumps(event, separators=(",", ":"))
            print(data, file=log, flush=True)

        for i in range(2):
            measure([9000 + i], "serial")
        calibration = [measure([9100 + i], "serial")[0] for i in range(8)]
        median = median8([r["end_us"] for r in calibration])
        deadline = int(median * 4)
        record(dict(calibration=calibration, deadline_us=deadline))
        print("CALIBRATION", median, "DEADLINE", deadline, flush=True)
        runs = []
        for group in range(RELEASES):
            burst = list(range(group * SIZE, group * SIZE + SIZE))
            for schedule in policy_order(group):
                rows = measure(burst, schedule)
                entry = dict(group=group, schedule=schedule, rows=rows)
                record(entry)
                runs.append(entry)
                print(
                    "RELEASE",
                    group,
                    schedule,
                    len(rows),
                    "max_us",
                    max(r["end_us"] for r in rows),
                    flush=True,
                )
        trace = dict(
            format="bb-fixed-decode/1",
            model="Qwen3-8B",
            protocol_sha256=fingerprint((ROOT / "subnet/infra/PLAN.md").read_bytes()),
            source_sha256=fingerprint(Path(__file__).read_bytes()),
            workload_sha256=fingerprint((ROOT / "subnet/infra/common.py").read_bytes()),
            weights_manifest_sha256=fingerprint(
                (ROOT / "evidence/vsr/model.sha256").read_bytes()
            ),
            torch=str(torch.__version__),
            transformers=transformers.__version__,
            device=torch.cuda.get_device_name(),
            precision="BF16",
            attention="sdpa",
            peak_bytes=torch.cuda.max_memory_allocated(),
            prefix=PREFIX,
            requests_per_release=SIZE,
            calibration=calibration,
            deadline_us=deadline,
            runs=runs,
        )
        for g in range(RELEASES):
            first, second = runs[2 * g : 2 * g + 2]
            assert {first["schedule"], second["schedule"]} == set(SCHEDULES)
            assert [(r["request"], r["token_sha256"]) for r in first["rows"]] == [
                (r["request"], r["token_sha256"]) for r in second["rows"]
            ]
        with dest.open("x") as fp:
            json.dump(trace, fp, indent=2)
            fp.write("\n")
    print("COMPLETE", len(runs), fingerprint(dest.read_bytes()), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    start = time.monotonic()
    capture(args.model, args.out)
    print("SECONDS", round(time.monotonic() - start, 3))
