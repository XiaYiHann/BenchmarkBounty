# Would the corrected score help a buyer choose?

**For a buyer who needs all 32 tokens on time, the scheduler selected by the audited metric delivered 16 more prefixes across 32 new requests under load.** It produced 12 fewer on-time first tokens. At light load the two policies tied. Which metric to trust depends on what the buyer needs.

[Fixed plan](../../subnet/utility/PLAN.md) · [Inputs and schedules](../../subnet/utility/workload.py) · [Measurement](../../subnet/utility/measure.py) · [Arrival times and hashes](trace.json) · [Recomputed results](report.json)

We selected the schedulers on the [earlier 64-input experiment](../infra/README.md). With the deadline fixed at 8,403,088 microseconds, v1 picked round-robin because more requests started in time. The audited v2 picked serial because more requests received 32 tokens in time. Those choices and the original deadline were kept fixed for this subsequent experiment.

| New workload | Round-robin, first token | Serial, first token | Round-robin, 32 tokens | Serial, 32 tokens |
|---|---:|---:|---:|---:|
| Four bursts of eight | 32/32 | 20/32 | 0/32 | 16/32 |
| Four bursts of two | 8/8 | 8/8 | 8/8 | 8/8 |

All four eight-request bursts gained four complete deliveries each. No two-request burst gained a delivery. The forty new inputs are synthetic software operations prompts. Each ran with both schedules, on one A100 with the same Qwen3-8B weights as the first study. All forty input and generated-prefix hash pairs matched. No prefix contained EOS. The trace includes one host-observed arrival timestamp for each of 2,560 tokens across the eighty executions. Input preparation was outside the clock. Queuing within the burst was included. Execution continued after the deadline.

The program took 197.22 seconds including model startup, under the 380-second cap. The source, plan, original trace and local model manifest were checked before the run. Their identities can be verified from the capture and repository. The freeze is a local record. The run tests a specific scheduling choice, without batching, one sequence per model call. Four bursts per load do not establish production performance or commercial utility. The results do not affect awards or certify additional data.

## Replay

After [setup](../../subnet/README.md#run-the-evidence-first), CPU verification reconstructs the choices on the old data and replays every token position from the new arrival arrays. It rejects changed inputs, incomplete bursts, mismatched generations or an altered deadline.

```sh
python -m subnet.utility.analysis --check
python -m pytest -q tests/test_utility.py
```

For a separate measurement, provide a dedicated A100, PyTorch and Transformers matching [the trace](trace.json), and the original local Qwen3-8B files matching [the manifest](../vsr/model.sha256). From a Linux shell in this checkout, set `MODEL` to that checkpoint directory and expose only the chosen idle GPU. Use a fresh output path. Timing will vary.

```sh
manifest="$PWD/evidence/vsr/model.sha256"
(cd "$MODEL" && sha256sum --check "$manifest") || exit 1
mkdir -p .scratch
timeout --signal=INT -k 15s 380s python -m subnet.utility.measure --model "$MODEL" --out .scratch/choice.json
python -m subnet.utility.analysis --trace .scratch/choice.json
```

The [capture SHA-256](../../subnet/utility/analysis.py) identifies the exact file bytes. The report's `trace_digest` uses canonical JSON so whitespace has no effect.
