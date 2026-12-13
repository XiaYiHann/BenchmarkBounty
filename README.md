# Benchmark Bounty

**Trusted Evaluation for Everyone.** · **Who benchmarks the benchmarks?**

Anyone can build a benchmark. Anyone can challenge a benchmark. Anyone can prove their AI's capabilities. Anyone can find the right AI for their needs.

**Bittensor Track 1 · Build a Subnet · 数据与模型评估** · **EthanXIA**

[Watch the 60-second demo film](https://github.com/XiaYiHann/BenchmarkBounty/raw/refs/heads/main/promo/Benchmark-Bounty.mp4) · [Film source](promo/README.md) · [7-slide deck](pitch/Benchmark-Bounty-Track1.pdf) · [中文讲稿](pitch/README.md) · [中文提案](PROPOSAL.md) · [AI Infra evidence](evidence/infra/README.md) · [MATH-500 evidence](evidence/vsr/README.md) · [Provenance](NOTICE.md)

## Positioning in the Bittensor ecosystem

Lium (`SN51`) commoditized **Compute**. Chutes (`SN64`) commoditized **Inference**. Affine (`SN120`) commoditized **Model Improvement**. **Benchmark Bounty commoditizes Benchmark Integrity** — sitting at the **Evaluation Integrity** layer of the AI stack so other subnets, AI developers, and buyers can rely on verifiable, revocable benchmark standards.

- **Inherited pillars**: Open marketplace commercialization (**Lium / Chutes**), cumulative verifiable improvement (`Benchmark v1 → Challenge → Verify → Fix → Benchmark v2`, **Affine**), and rule-bound proof of capability (**Vanta**).
- **Economic value framework**: $\text{Economic Value} \propto D\text{ (Demand)} \times I\text{ (Integrity)} \times U\text{ (Utility)}$ (analytical framework, not an implemented emission formula). Today's MVP validates **Integrity** end-to-end; real demand, willingness to pay, and field **Utility** remain explicit next-stage pilot goals.

## Verified cross-domain audits & local Subtensor Yuma readbacks

All three task adapters run across **1 validator + 4 independent OS HTTP miner processes** (Bittensor v11 SR25519 bidirectional signed HTTP + challenge-layer commit-reveal + $O(k)$ spot-check recomputation) and settle weights & BLAKE2b commitments on isolated local Subtensor devnets (Bittensor 11.3.11, zero real TAO).

| Task & verified artifact | Audit scope & key finding | Local devnet blocks | Normalized miner split |
|---|---|---|---|
| **AI Infra** (`inference-deadline`) · [evidence/infra/localnet.json](evidence/infra/localnet.json) | Same A100 + Qwen3-8B + 64 identical 32-token pairs (128 signed rows); TTFT-only v1 (`64 vs 32`) flips under full 32-token deadline v2 (`0 vs 31`, **8/8 groups reversed**, 65 diffs, 1 tied cause) | Archive Devnet B · `NetUID 4` · `#4202` weights · `#4210` commit · `#4243` Yuma | `35% / 35% / 15% / 15%` |
| **Mathematics** (`vsr-math500`) · [evidence/subnet/localnet.json](evidence/subnet/localnet.json) | Public VSR Qwen2.5-7B archive (`5,709` in-scope / `8,000` rows, `367` questions); `M266` `\frac` vs `\dfrac` flips `0/16 → 16/16`; `84` diffs across `9` questions (`77.28% → 78.75%`), 1 cause | Devnet A · `NetUID 6` (plus Archive B `NetUID 2`) · `#4670` weights · `#4704` Yuma | `70% / 0% / 15% / 15%` |
| **Retrieval** (`retrieval-at-2`) · [evidence/subnet/archive/retrieval.json](evidence/subnet/archive/retrieval.json) | Synthetic 8-row Top-2 distinct-hit adapter (`4→0` diffs across **2 distinct root causes**: duplicate hit & off-cutoff) | Archive Devnet B · `NetUID 3` · `#710` weights · `#718` commit · `#752` Yuma | `35% / 35% / 15% / 15%` |

Plus an independent **A100 Qwen3-8B holdout** ([answers.json](evidence/vsr/answers.json), [holdout.json](evidence/vsr/holdout.json)) on 256 deduplicated fraction-enriched MATH questions (`176` in-scope after excluding 77 length-cap and 3 unsupported-syntax rows): string `149` → unified LaTeX `163` (+14) → exact rational `165` (+2), `+16` changed decisions with 0 auditor disagreements.

### One-command offline verification

```sh
.venv/bin/python -m subnet --verify evidence/infra/localnet.json
.venv/bin/python -m subnet --verify evidence/subnet/localnet.json
.venv/bin/python -m subnet --verify evidence/subnet/archive/math.json
.venv/bin/python -m subnet --verify evidence/subnet/archive/retrieval.json
.venv/bin/python -m subnet.api --check
.venv/bin/python -m subnet.discovery --need infra
.venv/bin/python -m subnet.discovery --need infra --field-evidence
```

## Run the interactive Benchmark Marketplace & Bounty Board

Python 3.12 and [uv](https://docs.astral.sh/uv/) are sufficient. No wallet, GPU, external API, or mainnet registration is required.

```sh
git clone https://github.com/XiaYiHann/BenchmarkBounty.git
cd BenchmarkBounty
./start.sh
```

Open [http://127.0.0.1:8519](http://127.0.0.1:8519) (Chinese UI, Chutes-inspired archival paper aesthetic):
1. **评测广场（Benchmark Directory）**：按领域分类浏览（AI Infra / 数学 / 检索 / 代码 / 机器人 / 科研），查看 v1 vs v2 翻转对比与 Integrity/Utility 边界。
2. **悬赏任务（Claimable Bounty Board）**：认领开放的找错悬赏（70 积分）或独立复核任务（15 积分），完成三步举证、复算与结算，或发布新悬赏。
3. **验证与证据（Verification & On-Chain Proofs）**：实时派生 4 个独立 OS 矿工进程、查看三任务开发链 Yuma 读回、运行双矿工策略对战，或检索 128 行 AI Infra / 5,709 行 MATH-500 原始记录。

## Reproduce tests & archives without a browser

```sh
mkdir -p .scratch
.venv/bin/python -m subnet --task inference-deadline --out .scratch/infra-http.json
.venv/bin/python -m subnet --task retrieval-at-2 --out .scratch/retrieval-http.json
.venv/bin/python vsr_trial.py --receipt .scratch/order.json
.venv/bin/python verify_receipt.py .scratch/order.json
.venv/bin/python -m experiment.evaluate --archive --check evidence/vsr/archive.json
.venv/bin/python -m experiment.evaluate --projection evidence/vsr/answers.json --check evidence/vsr/holdout.json
.venv/bin/python -m pytest -q
```

## Explicit engineering boundaries

- **Strict ledger separation**: Buyer simulated escrow credits (100 points, integer hundredths) and local devnet Yuma emissions are accounted separately (single validator takes ~50% of devnet emission; miners split their side according to normalized contribution weights).
- **Local devnet only**: Isolated single-authority loopback Subtensor node (`127.0.0.1`), no Finney/testnet/mainnet deployment, no real TAO. Commit-reveal runs in the challenge evidence layer (`CommitRevealWeightsEnabled: false` on devnet); miner ports bootstrap over local pipes because `serving.rs` blocks `127.0.0.1` axon addresses.
- **Scope honesty**: Audits validate reproducible scoring contracts (**Integrity**), not intentional model cheating or downstream business **Utility**. Local OS process separation does not establish real-world Sybil resistance. See [external studies](evidence/README.md) for the five published background cases.

## License

Original code and documentation are [MIT](LICENSE). Third-party datasets and software retain their terms. See [NOTICE.md](NOTICE.md).
