# Reviewer guide

Benchmark Bounty is a Bittensor Track 1 (Build a Subnet) prototype for an open market in benchmark integrity. It audits the evaluation rules themselves, rather than ranking new AI models. The goal is to make trustworthy, task-specific evaluations available to AI service providers and buyers.

## Choose a review path

| Purpose | Entry point |
|---|---|
| See the project in one minute | [60-second video](promo/Benchmark-Bounty.mp4) · [Video timeline](#video-timeline) |
| Read the pitch | [Seven-slide PDF](pitch/Benchmark-Bounty-Track1.pdf) · [Chinese pitch script](pitch/README.md) · [Chinese proposal](PROPOSAL.md) |
| Understand the system and economics | [Repository overview](README.md) · [Protocol and local subnet](subnet/README.md) · [Economics](evidence/economy/README.md) |
| Inspect evidence without installing anything | [Evidence index](evidence/README.md) · [Saved demo replay](evidence/demo/replay.json) |
| Run a fresh demonstration | [Demo setup](evidence/demo/README.md) · [Quick start](README.md#try-it-locally) |

## Video timeline

This English visual-content summary is adapted from the [original Chinese production notes](promo/README.md). It is not a verbatim audio transcript or an independent inspection of the video file.

| Time | What is shown | What it establishes |
|---|---|---|
| 00–09 s | Two delivery timelines | Conceptual illustration: a timely first token is different from a timely complete delivery. |
| 09–20 s | Actual AI Infra interface | The same outputs are scored differently: 65 changed decisions, with winners reversed in all eight load groups. [Evidence](evidence/infra/README.md) |
| 20–32 s | Marketplace, bounty board and certification | Publish, challenge, two-reviewer full audits, validator checks, repair and recertification. |
| 32–44 s | Simulated points and Yuma readback for three tasks | 70 points allocated by root cause; each reviewer earns 7.5 per version. The development-chain observations are separate from customer accounting. |
| 44–53 s | Six domains and the adoption workflow | AI Infra, Math and Retrieval are prototype adapters; the other three domains are roadmap illustrations. |
| 53–60 s | Brand and repository | EthanXIA, Bittensor Track 1. The 84-to-0 result refers to the scoped math audit. |

The AI Infra results use 128 measured rows (64 paired requests); paired outputs are identical. The math result concerns 5,709 eligible archived responses, with 84 corrected equivalent-answer rejections across nine questions. Neither example establishes intentional cheating.

## Claim-to-evidence index

| Claim | Evidence | Scope |
|---|---|---|
| The choice of metric can change which AI service is preferred | [A100 timings](evidence/infra/README.md) · [Held-out utility](evidence/utility/README.md) | Measured scheduling trade-offs, not a universal ranking |
| A scoring rule can falsely reject mathematically equivalent answers | [MATH-500](evidence/vsr/README.md) · [Changed rows](evidence/vsr/differences.csv) | Exact-rational scope of the archived responses |
| Payment does not buy a passing certificate | [Settlement receipts](evidence/settlement/README.md) | Defective version denied; clean order and signed withdrawal example |
| The prototype can allocate rewards and fund re-audits | [Economics](evidence/economy/README.md) | Simulated points, not commercial revenue or TAO payments |
| Miner weights and evidence commitments were recorded on Subtensor | [Chain receipts](evidence/subnet/README.md) | Historical local development-chain observations only |
| Buyer acceptance distinguishes operator-key groups | [Community acceptance](evidence/community/README.md) | Disjoint keys, not verified independent real-world owners |

## Reproduce and inspect

Use Python 3.12 and uv. The setup below requires internet access to install dependencies; the demo subsequently runs on CPU without a wallet, external API or live blockchain.

```sh
git clone https://github.com/XiaYiHann/BenchmarkBounty.git
cd BenchmarkBounty
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements-dev.txt
.venv/bin/python -m subnet.demo
.venv/bin/python -m subnet.demo --replay
.venv/bin/python -m subnet.audit
.venv/bin/python -m pytest -q
```

For the interactive web interface, run `./start.sh` and visit `http://127.0.0.1:8519`. The complete publish/challenge/repair/recertify/purchase/revoke walkthrough is in the [main README](README.md#try-it-locally).

## Implementation map

- Signed miner/validator communication: [subnet/transport.py](subnet/transport.py).
- Audit market and settlement: [subnet/market.py](subnet/market.py), [bounty/ledger/](bounty/ledger/).
- Metered evaluation usage: [subnet/exchange.py](subnet/exchange.py).
- Chain evidence verification: [subnet/proof.py](subnet/proof.py).
- Web workbench: [bounty/desk.py](bounty/desk.py), [web/](web/).
- Tests and experimental methods: [tests/](tests/), [experiment/METHODS.md](experiment/METHODS.md).

## Evaluation boundaries

The current prototype uses three fixed adapters. Four miner processes and one validator demonstrate protocol separation; all operators belong to a single demo team. No public subnet deployment, verified independent operator ownership, real TAO payments or measured commercial demand is claimed. The proposed revenue-to-audit loop is a business hypothesis; the local usage experiment demonstrates accounting behavior under simulated points. Historical GPU measurements, local chain observations, synthetic retrieval data and live CPU demo results should be interpreted separately.
