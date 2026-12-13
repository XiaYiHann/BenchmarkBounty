# Can an audited score improve a specific purchase decision?

This is an additional lab pilot for Benchmark Bounty. It does not change the grading contract, the original measurements, the payout rule or the ledger. It uses no buyer traffic. The signed asset is evaluated on a held-out workload with no extra rewards.

## Freeze before measuring

Use the [original scheduling study](../../evidence/infra/README.md) at commit `80b91780020b5800da91b81717e4b3c56cb360ab`. At the fixed deadline of 8,403,088 microseconds, the first-token score selects round-robin (64 vs 32). The complete-prefix score selects serial (31 vs 0). Choose both policies **now**, before seeing any new timings. Do not recalibrate the deadline, optimize either scheduler, substitute a different metric or omit a load.

The buyer wants the full 32 generated tokens before or at the common deadline. The primary quantity is serial completions minus round-robin completions on 32 previously unseen requests in four bursts of eight. A strictly positive difference supports a benefit in this specific workload. A zero or negative difference is recorded as such. Preserve per-burst results, time-to-first-token counts and their reverse preference as a trade-off for another buyer. A separate light-load control uses four bursts of two. We expect less difference there. Keep the two denominators separate. There are only four bursts per load. No statistical generalization is intended.

## Execution

- One idle A100, the original locally cached Qwen3-8B weights, BF16, greedy cached decoding, SDPA, one sequence per call, local monotonic clock. The host observes each selected token. Exclude model setup and input tokenization. Include all waiting time since the simultaneous release. Observe full fixed prefixes even if late or containing EOS. This is a scheduling experiment. Answer semantics, early stopping and HTTP delivery are out of scope.
- Two unmeasured warm-ups. Forty distinct synthetic service prompts about operating a software system. Keep their SHA-256 hashes disjoint from the prior study. Each request is processed twice. Round-robin goes first in pairs 0 and 3, serial goes first in pairs 1 and 2. Alternate the load order across pairs so each crossing of load order and schedule order occurs once. Keep all 80 measurements, including failures to meet the deadline.
- Compare decisions only if model, input and output hashes agree across each pair. Capture a new trace in a new directory. Verify the exact source and model manifests before running. Keep protocol, source, environment versions, timing and hashes. Never export prompts from users, model text, keys or weights.
- One measured attempt. Stop after 380 seconds for model startup and measurement. Retain the partial log if a technical failure requires diagnosis. No performance-based retries. The code and plan are hashed locally before launch. This is a locally frozen plan without a third-party timestamp.
