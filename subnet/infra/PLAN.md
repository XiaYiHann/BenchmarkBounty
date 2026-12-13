# Inference scheduling audit protocol

This is a separate controlled workload. The earlier MATH and retrieval orders retain their original scoring rules.

## Buyer contract

Eight pre-tokenized requests arrive together. For each request the buyer wants a fixed 32-token decode prefix by the common deadline. A first token alone is insufficient. Neither answer quality nor natural stopping is scored. We continue decoding for measurement even past the deadline. No model text is exported.

The question is whether judging only the first token can favor a different scheduler from judging delivery of all 32 tokens. A reversal requires strict opposite orderings of the two schedules over all 64 requests. Ties and negative results stay in the report.

## Procedure locked before timing

- One idle A100, Qwen3-8B, BF16, greedy cached decoding, one sequence per model call. Keep both model and input prompts identical across the two schedules. Record the weight manifest digest. Keep input preparation and tokenizer time outside the timed interval. Synchronize the GPU at release and fetch each selected token before recording its time. Record integer microseconds. This is an instrumented scheduling test, not an HTTP latency measurement.
- Use 10 calibration prompts, 2 for unmeasured warmup and 8 for measured single-request completion times. Fix the deadline to four times the median of those eight times, before evaluating either scheduler. Report the same traces at three and five times that median as sensitivity checks. With a deadline at the slowest completion every prefix must pass.
- Eight independent releases of eight requests, 64 paired inputs in all. The round-robin scheduler advances each sequence by one token per cycle. The serial scheduler finishes all 32 tokens for one sequence before advancing to the next. Alternate which scheduler runs first by release. Both use the same request order and model calls. No batching, speculative decoding, or request cancellation. The fixed-length workload ignores EOS and reports its occurrence.
- Measure time to first token and time to the 32nd token from each group release. Store per-request prompt and token IDs as hashes only. Require complete paired measurements and matching output digests before attributing any difference to the scoring rule. Show per-release counts. Do not remove slow cases, tune a deadline on the evaluation group or claim a universal scheduling advantage.
- The first metric counts requests whose first token arrived by the deadline. The second counts requests whose full prefix arrived by the deadline. Both use **all issued requests** as the denominator. Submit any differing decisions under one payable root, early response versus completed delivery. A mismatch tests the implementation of this buyer contract. It makes no claim that measuring TTFT is itself a defect.
- Single-run budget is 12 GPU minutes including initialization. Retry only for technical failure and record it. No external inference API. Input generation is deterministic and independent of the model. This is a controlled microbenchmark, with no actual customer traffic or agent marketplace.

[Serving metrics in vLLM](https://docs.vllm.ai/en/stable/benchmarking/cli/) distinguish time to first token and end-to-end latency. The experiment uses its own clock and scheduling loop. No vLLM results or upstream defects are claimed.
