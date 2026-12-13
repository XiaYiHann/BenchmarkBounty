# Evidence and replication

Start in the repository root with the Python environment installed as described in the [quick start](../../README.md). The [data notice](../../NOTICE.md) identifies upstream authors and licenses. The demonstration is deterministic apart from order IDs, times and ephemeral keys.

## 1 · Reconstruct the archive

[Source revisions and SHA-256 checks](../../bounty/math500/vsr_data.py) bind each record to its original files. The script verifies all 500 question IDs, prompt text, raw references and the 8,000 preliminary text labels. Each of the 16 samples per question is unique by index. Retained records have a completed generation, an extracted boxed answer and the expected normalization.

```sh
.venv/bin/python -m bounty.math500.vsr_data --fetch
.venv/bin/python -m bounty.orders.vsr_trial
.venv/bin/python -m bounty.audit.verify_receipt evidence/vsr/receipt.json
.venv/bin/python -m bounty.audit.verify_receipt evidence/vsr/race.json
.venv/bin/python -m bounty.audit.verify_receipt evidence/vsr/replication-receipt.json
.venv/bin/python -m bounty.math500.worked_examples
```

The first command downloads the two pinned upstream files into a local cache and compares the rebuilt projection to the supplied compressed one. All other commands work offline. The uncompressed projection SHA-256 is `f7ddc12bcf5531f4f2ceb22be7facffb43249d6dbc8e8fcf0d29b66020a488be`. Line numbers are one-based and the line hash includes the original line terminator. In M266.00, the question and sample indices are zero-based. The first record for that question is source line 4,257.

The scalar grammar accepts signed integers, finite decimals and a narrow subset of simple fractions. It excludes zero denominators, algebraic expressions, intervals and unconstrained text. The shape filter excludes 2,128 responses by reference type and 163 more by output type. Within 5,709 retained records there are 700 distinct answer-reference pairs. The exact reference, integer cross-products, a GCD-based patch and Math-Verify 0.9.0 agree on all 5,709 decisions. Holding the sample fixed, 4,412 text positives become 4,496 numerical positives. Of the 84 changes, 50 involve LaTeX fraction commands, 23 decimal and fractional notation, and 11 unreduced fractions. No lexical positive becomes negative in scope.

See the [CSV](differences.csv), [nine mathematical derivations](derivations.json) and [Linux reproduction log](replication.txt). The nine derivations are hand-authored checks after identifying the discrepancies. They do not validate the models' explanations. For example, the island problem assumes independent events. An explicit lowest-terms or presentation requirement would need an additional policy.

Both completed orders use the same full-scope check. In the [manual example](receipt.json), Nova submits M266.00 first, Atlas submits the same cause on M162.00 and then disputes a genuinely unequal pair on M326.05. In the [strategy race](race.json), the first valid challenge comes from Atlas. The independent checker reconstructs the signature messages, transfer amounts and certification hashes. These are local test identities. The verifier cannot establish who controlled them. The second machine reproduced the same decision hashes, payouts and coverage with a new order and new keys.

## 2 · Recompute both comparisons offline

```sh
.venv/bin/python -m experiment.evaluate --archive --check evidence/vsr/archive.json
.venv/bin/python -m experiment.evaluate --projection evidence/vsr/answers.json --check evidence/vsr/holdout.json
```

The [selection protocol](../../experiment/selection.md) fixes the order of specialist queues and seeds. We filter to complete, eligible, string-negative cases. At a budget of 12 candidate submissions per permutation the means over 1,000 shared random orders are as follows.

| Selector | Archive hits | Archive questions | Forms | New sample hits | New questions | Forms |
|---|---:|---:|---:|---:|---:|---:|
| Random | 0.798 | 0.755 | 0.680 | 7.136 | 7.136 | 1.709 |
| Fraction typography | 12.000 | 3.546 | 1.000 | 12.000 | 12.000 | 1.000 |
| Decimal vs fraction | 10.591 | 2.447 | 1.000 | 7.643 | 7.643 | 2.000 |
| Unreduced fraction | 11.000 | 2.000 | 1.000 | 7.136 | 7.136 | 1.709 |
| Round robin | 11.156 | 5.849 | 3.000 | 12.000 | 12.000 | 2.000 |
| Central exact scan | 12.000 | 5.905 | 2.829 | 12.000 | 12.000 | 1.948 |

See [all archive results](archive.json) and [all new-sample results](holdout.json) for budgets 6, 12 and 24, including the chance of finding the one payable cause. The archive has 1,297 candidates and the new sample has 27. The scanner computes exact equivalence across the candidate pool before review. Each specialist has a different predicate, and round robin uses three. Only submission slots are matched. The seed distribution measures order sensitivity on fixed records. It does not estimate population uncertainty. No payments are simulated for these permutations.

## 3 · New model, disjoint questions

The [plan](../../experiment/METHODS.md) fixed the sample, model, budget and exclusions before inspecting generations. All 500 MATH-500 questions matched the 5,000-question source. We excluded overlaps including whitespace variants, found 644 eligible non-integer rational references, then chose 256 distinct prompts in a fixed SHA-256 order. The prompt file contained only IDs, question text and hashes. Labels were kept separate. This design cannot rule out training exposure or paraphrases.

A local Qwen3-8B checkpoint generated once per question with thinking disabled, greedy decoding, batch size 16 and a 1,024-token cap. One A100 completed the run in 1,176.43 seconds including model loading, with 21.93 GB peak allocated memory. See [timings](timing.json), [checkpoint fingerprints](model.sha256) and [final-answer projection](answers.json). The original generation file SHA-256 is `991e5508e63f727f2ef0611dc11606046b61525a81fe216031335006f83210d6`.

Of 256 attempts, 77 reached the generation limit and three emitted unsupported final expressions. Of 176 eligible completions, 149 matched literally, 163 matched after normalizing only fraction macros and 165 matched numerically. Fourteen of sixteen changes are fraction typography, two are decimal notation. This sample is enriched for non-integer rationals and conditional on finishing. It does not estimate general model accuracy or the rate of errors in the full benchmark.

To regenerate with a compatible local checkpoint, use Python 3.12 with PyArrow for sampling. Run the generation command in a GPU environment with PyTorch, Transformers and Accelerate installed. For the original versions see the timing log. Different environments can change generated tokens. The two offline checks above require neither model weights nor a GPU.

```sh
.venv/bin/python -m bounty.math500.vsr_data --fetch
uv pip install --python .venv/bin/python pyarrow==26.0.1
curl -fLsS https://huggingface.co/datasets/SevenAIGmbH/MATH-lighteval/resolve/0530c78699ea5e8eb5530600900e1f328b48acad/data/test-00000-of-00001.parquet -o .scratch/data/unseen.parquet
.venv/bin/python experiment/sample.py .scratch/data .scratch/holdout
CUDA_VISIBLE_DEVICES=0 python experiment/generate.py --model "$QWEN3_MODEL_DIR" --prompts .scratch/holdout/prompts.json --output .scratch/holdout/my-generations.jsonl
.venv/bin/python -m experiment.evaluate --generations .scratch/holdout/my-generations.jsonl --gold .scratch/holdout/gold.json --save-projection .scratch/holdout/my-answers.json
```

The supplied projection permits complete recalculation of numeric grading and candidate selection. Rechecking extraction, termination and raw hashes against the original private run would require the original responses. The original responses are excluded from the public repository.
