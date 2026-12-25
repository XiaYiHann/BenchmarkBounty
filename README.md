# Benchmark Bounty

**Trusted Evaluation for Everyone — The Integrity & Grading Layer for the Bittensor Ecosystem.**

`2026 Bittensor Global Hackathon` · `Track 1: Build a Subnet` · `Python 3.12` · `Bittensor v11.3.11` · `247 Tests` · `EthanXIA`

[Submission pack](docs/HACKATHON_SUBMISSION.md) · [Testnet runbook](docs/TESTNET_DEPLOY.md) · [Incentive & security proof](docs/INCENTIVE_ANALYSIS.md) · [Run the MVP](evidence/demo/README.md) · [60-second video](promo/Benchmark-Bounty.mp4) · [Seven-slide deck](pitch/Benchmark-Bounty-Track1.pdf) · [中文提案](PROPOSAL.md) · [中文讲稿](pitch/README.md)

**Who benchmarks the benchmarks?** A buyer needs 32 complete tokens within 8.403 seconds. Same A100, same Qwen3-8B, same 64 paired inputs, identical 32-token outputs — a first-token leaderboard picks round-robin, which delivers **0 / 64** complete prefixes on time. Serial delivers **31 / 64**. **65 of 128 decisions flip** because the metric changed.

Benchmark Bounty turns evaluation integrity into a Bittensor subnet. Sponsors fund an audit contract; challengers compete via commit–reveal to find reproducible counterexamples; independent auditors verify every row for the same fee whether they find a bug or confirm a fix; a validator spot-checks disagreements plus a precommitted blind sample, pays once per cause, issues a revocable certificate, and commits weights + receipt hashes on Subtensor.

```text
Sponsor (AuditSpec / Contract)
        │
        ▼
  [1] Publish ──▶ [2] Commit-Reveal Challenge ──▶ [3] Dual Independent Audit v1
                                                           │
  [6] Subtensor Weights + BlakeTwo256 ◀── [5] 70/30 Settle ◀── [4] Repair & Audit v2
      (Localnet NetUID 8 verified · Testnet v11 + CRv2/UID-0 ready)
```

## What's New for 2026 Bittensor Global Hackathon

Built cleanly on top of the 2026-12-13 Proof of Intelligence Ideathon baseline (`811d4d7`; full disclosure in [docs/HACKATHON_SUBMISSION.md](docs/HACKATHON_SUBMISSION.md)):

- **Declarative JSON `AuditSpec` SDK** ([subnet/specs.py](subnet/specs.py)): Safe `benchmark-bounty-spec/1` contracts with zero `eval`/`exec`, 3 independent exact-arithmetic engines, `--spec` CLI execution, and 2 showcase specs — 60-row LLM tool-calling equivalence ([tool_call_json_audit.json](examples/specs/tool_call_json_audit.json)) and 32-row multi-stage inference SLA ([custom_sla_audit.json](examples/specs/custom_sla_audit.json)).
- **Standalone Multi-Host TCP Daemons + Bittensor v11 Testnet Layer** ([subnet/node.py](subnet/node.py), [subnet/testnet.py](subnet/testnet.py)): Real TCP miner/validator processes with `/healthz`, Prometheus `/metrics`, `--loop`, hard mainnet guard (`FINNEY_GENESIS_HASH` check), signed `bb-node/1` peer discovery, CRv2 `CommitWeights` auto-handling, `--burn-uid0-on-zero`, and operator runbook ([docs/TESTNET_DEPLOY.md](docs/TESTNET_DEPLOY.md)).
- **Adversarial Security & Economic Sustainability Suite** ([subnet/adversarial.py](subnet/adversarial.py), [docs/INCENTIVE_ANALYSIS.md](docs/INCENTIVE_ANALYSIS.md)): Exact hypergeometric spot-check bounds, `8/8` commit–reveal & auth attacks blocked (`0.00` pts), `6/6` single-auditor dishonesty caught, Sybil cap invariance + tie-split dilution quantification, `O(k + |D|)` scaling, UID-0 burn analysis, and denominator-separated dTAO tables.
- **Bilingual EN/中文 Taostats-Grade Workbench** ([bounty/desk.py](bounty/desk.py), [web/](web/), [subnet/api.py](subnet/api.py)): Instant `EN / 中文` switch, 3-segment `Protocol` console — `Overview & Proofs` (6-stage pipeline, `/api/protocol`, provenance cards, embeddable SVG badges `GET /badge/<case>.svg`), `Security & Economics` (`/api/security`, `/v1/adversarial`), and interactive `Custom SDK Playground` (`/api/specs`, `POST /api/specs/run`, `/v1/specs`) — plus microsecond latency bars and MATH-500 exact rational trace drawer.
- **Production Container & CI Packaging** ([Dockerfile](Dockerfile), [docker-compose.yml](docker-compose.yml), [CI workflow](.github/workflows/ci.yml)): Non-root Python 3.12 + `uv` image, `/health` checks, hotkey-only `:ro` Testnet miner template (`coldkey` offline), and GitHub Actions running `make check`, adversarial JSON audit, and `--spec` E2E smoke test.

## Try it locally

Use Python 3.12 and [uv](https://docs.astral.sh/uv/). Install once with internet access. The demo, `AuditSpec` SDK, adversarial suite, and workbench then run on CPU without a wallet, external API, or live blockchain.

```sh
git clone https://github.com/XiaYiHann/BenchmarkBounty.git
cd BenchmarkBounty
make setup
make demo
```

| Goal | From the repository root |
|---|---|
| Open the bilingual EN/中文 marketplace, bounty board, protocol explorer & evidence view | Run `./start.sh` (or `docker compose up --build workbench`) and visit `http://127.0.0.1:8519` |
| Run a declarative JSON `AuditSpec` competition (LLM tool-calling, 60 rows) | `make spec-demo` |
| Reproduce the deterministic adversarial security & economic analysis | `make adversarial` |
| Verify an existing order without starting miners | `make replay` |
| Check all captured orders and chain observations | `.venv/bin/python -m subnet.audit` |
| Inspect standalone multi-host Testnet miner/validator CLI flags | `.venv/bin/python -m subnet.node --help` |
| Run the full verification & pytest gate | `make check` |
| Run demo or adversarial suite in Docker | `docker compose --profile demo run --rm demo` · `docker compose --profile adversarial run --rm adversarial` |

**Run the same-order web demo.** In the bounty board, publish the default MATH-500 task, challenge the suggested example, verify it, select Iris and Orion in turn, then settle. Publish v2 and repeat verification, both audits and settlement. On the certificate, click through five simulated buyers and start the funded review. Each purchase regrades the same 5,709 archived responses. The 50 points fund 40 for the creator, 0.75 for each new reviewer and 8.50 retained in the order. One sales window is supported per certificate. Revocation stops further sales and preserves prior payments.

Export the active receipt and run `.venv/bin/python -m bounty.audit.verify_receipt FILE.json`. To repeat the browser test with Chrome installed and Playwright available to Python, run `python3 scripts/web_story.py`. It saves the pre-withdrawal database, screenshot and receipt under `.scratch/` and tests withdrawal on a temporary copy.

The default demo starts **four miner processes and one validator**. It signs a new infrastructure audit, meters evaluations and rechecks a previously certified math release. The terminal labels historical GPU measurements and local chain observations separately. [Inspect a replay without installing anything](evidence/demo/replay.json).

If you prefer calling `uv` directly without Make: `uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements-dev.txt && .venv/bin/python -m subnet.demo`.

## Follow the evidence

| Buyer question | Result | Reproduce |
|---|---|---|
| Did the metric change the winner? | 65 of 128 scheduling decisions changed across 64 paired inputs. Round-robin led 64 to 32 on first tokens. Serial led 31 to 0 on completed prefixes. | [A100 timings](evidence/infra/README.md) |
| Did the new choice help on unseen inputs? | Under load, 16 more complete deliveries in 32 requests, at the cost of 12 fewer timely first tokens. At light load both delivered 8 of 8. | [Held-out study](evidence/utility/README.md) |
| Can equivalent math answers be rejected? | 84 differences across nine questions in 5,709 eligible public responses. The corrected exact-rational rule resolved all 84 in scope. | [MATH-500 audit](evidence/vsr/README.md) · [Changed rows](evidence/vsr/differences.csv) |
| Can paying for an audit guarantee a pass? | The defective version was denied a certificate. A separate clean order passed and has a signed withdrawal example. | [Settlement receipts](evidence/settlement/README.md) |
| Can one endorsement stand in for two teams? | The synthetic retrieval example has one qualifying team. The infrastructure and math releases each have three disjoint sets of keys at issuance. | [Buyer acceptance policy](evidence/community/README.md) |
| Can commit–reveal or lazy auditors game payouts? | `8/8` commit–reveal/auth attacks blocked (`0.00` pts); `6/6` single-auditor dishonesty caught; `70/m` Sybil cap conserved across `M=1..16`. | [Incentive analysis](docs/INCENTIVE_ANALYSIS.md) |

## How the incentives work

**An audit order** reserves 100 simulated points. A pool of 70 is divided among eligible causes. The earliest valid reports for each cause share its allocation. Two reviewers earn 7.5 each per version, up to 30 across the original and repaired releases. Unused funds return to the sponsor.

**A separate usage experiment** meters 11 evaluations plus one free retry. Of 110 simulated points, 88 go to the publisher, 1.5 pay for a math re-audit and 20.5 remain in reserves. The 80/20 split is illustrative. [Follow the money](evidence/economy/README.md).

**Local Subtensor** recorded the validator's miner weights and a commitment to the signed evidence. NetUID 8 on development chain B pooled 101.5 points of work across the launch and re-audit before normalization. The Yuma result at block 9457 is separate from customer accounting. [Chain receipts](evidence/subnet/README.md) · [Rebuild a disposable subnet](subnet/README.md)

**Honest scope.** All demo operators belong to one team; keys and processes alone cannot establish independent ownership. Live public Testnet `NetUID` registration requires an operator `tTAO` wallet ([runbook](docs/TESTNET_DEPLOY.md)). There are no mainnet deployments, real TAO payments (`real_tokens: false`), enforced slashing bonds (`bond = 0%`), or measured commercial demand. A scoring discrepancy alone cannot establish intentional cheating.

## Repository guide

The two root Python files launch the web and Streamlit interfaces. For the seven standalone tools, see the [module commands](bounty/README.md#run-from-the-repository-root).

| Area | Start here |
|---|---|
| Hackathon submission & docs | [Submission pack](docs/HACKATHON_SUBMISSION.md) · [Testnet deploy](docs/TESTNET_DEPLOY.md) · [Incentive analysis](docs/INCENTIVE_ANALYSIS.md) |
| Audit results | [Evidence index and reproduction commands](evidence/README.md) |
| Declarative AuditSpec SDK | [SDK](subnet/specs.py) · [LLM JSON spec](examples/specs/tool_call_json_audit.json) · [Custom SLA spec](examples/specs/custom_sla_audit.json) |
| Local orders and scoring | [Python package guide](bounty/README.md) · [Ledger](bounty/ledger/) · [Audits](bounty/audit/) · [Math](bounty/math500/) |
| Signed HTTP, Testnet & adversarial suite | [Transport](subnet/transport.py) · [Market](subnet/market.py) · [Usage](subnet/exchange.py) · [Nodes](subnet/node.py) · [Testnet](subnet/testnet.py) · [Adversarial](subnet/adversarial.py) · [Chain verifier](subnet/proof.py) |
| Interactive workbench | [Server](bounty/desk.py) · [Web client](web/) · [Read-only evidence API](subnet/api.py) |
| Original Streamlit demo | [Entry point](app.py) · [Legacy views](legacy/) · `./start.sh --legacy` |
| Packaging & CI | [Dockerfile](Dockerfile) · [docker-compose.yml](docker-compose.yml) · [CI](.github/workflows/ci.yml) · [Makefile](Makefile) |
| Reproducibility | [Tests](tests/) · [Experiment methods](experiment/METHODS.md) · [External studies](evidence/README.md) |
| Presentation | [Slide build](pitch/remotion/README.md) · [Video notes](promo/README.md) |
| Licensing | [MIT](LICENSE) · [Data and third-party notices](NOTICE.md) |
