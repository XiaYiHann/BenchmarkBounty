# Benchmark Bounty

**Trusted Evaluation for Everyone.**

Bittensor · Track 1 · Build a Subnet · 数据与模型评估 · **EthanXIA**

[Run the MVP](evidence/demo/README.md) · [60-second video](promo/Benchmark-Bounty.mp4) · [Seven-slide deck](pitch/Benchmark-Bounty-Track1.pdf) · [中文提案](PROPOSAL.md) · [中文讲稿](pitch/README.md)

**Who benchmarks the benchmarks?** A buyer needs 32 tokens by a deadline. A first-token leaderboard picks a scheduler that delivers **zero** complete prefixes on time. With the same model, prompts and outputs, the other scheduler delivers **31 of 64**. The choice changes because the metric changes.

Benchmark Bounty lets a sponsor fund an audit of what a score means. Miners compete to find reproducible counterexamples. Reviewers earn the same fee for finding a problem or confirming a fix. A validator verifies the work, pays once per cause and issues a revocable certificate for the audited version.

## Try it locally

Use Python 3.12 and [uv](https://docs.astral.sh/uv/). Install once with internet access. The demo then runs on CPU without a wallet, external API or live blockchain.

```sh
git clone https://github.com/XiaYiHann/BenchmarkBounty.git
cd BenchmarkBounty
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements-dev.txt
.venv/bin/python -m subnet.demo
```

| Goal | From the repository root |
|---|---|
| Open the Chinese marketplace, bounty board and evidence explorer | Run `./start.sh` and visit `http://127.0.0.1:8519` |
| Verify an existing order without starting miners | `.venv/bin/python -m subnet.demo --replay` |
| Check all captured orders and chain observations | `.venv/bin/python -m subnet.audit` |
| Run the test suite | `.venv/bin/python -m pytest -q` |

**Run the same-order web demo.** In the bounty board, publish the default MATH-500 task, challenge the suggested example, verify it, select Iris and Orion in turn, then settle. Publish v2 and repeat verification, both audits and settlement. On the certificate, click through five simulated buyers and start the funded review. Each purchase regrades the same 5,709 archived responses. The 50 points fund 40 for the creator, 0.75 for each new reviewer and 8.50 retained in the order. One sales window is supported per certificate. Revocation stops further sales and preserves prior payments.

Export the active receipt and run `.venv/bin/python -m bounty.audit.verify_receipt FILE.json`. To repeat the browser test with Chrome installed and Playwright available to Python, run `python3 scripts/web_story.py`. It saves the pre-withdrawal database, screenshot and receipt under `.scratch/` and tests withdrawal on a temporary copy.

The default demo starts **four miner processes and one validator**. It signs a new infrastructure audit, meters evaluations and rechecks a previously certified math release. The terminal labels historical GPU measurements and local chain observations separately. [Inspect a replay without installing anything](evidence/demo/replay.json).

If you use Make, run `make setup` once, then `make demo`, `make web` or `make check`. The last command checks the submission paths, local documentation links, saved evidence and tests.

## Follow the evidence

| Buyer question | Result | Reproduce |
|---|---|---|
| Did the metric change the winner? | 65 of 128 scheduling decisions changed across 64 paired inputs. Round-robin led 64 to 32 on first tokens. Serial led 31 to 0 on completed prefixes. | [A100 timings](evidence/infra/README.md) |
| Did the new choice help on unseen inputs? | Under load, 16 more complete deliveries in 32 requests, at the cost of 12 fewer timely first tokens. At light load both delivered 8 of 8. | [Held-out study](evidence/utility/README.md) |
| Can equivalent math answers be rejected? | 84 differences across nine questions in 5,709 eligible public responses. The corrected exact-rational rule resolved all 84 in scope. | [MATH-500 audit](evidence/vsr/README.md) · [Changed rows](evidence/vsr/differences.csv) |
| Can paying for an audit guarantee a pass? | The defective version was denied a certificate. A separate clean order passed and has a signed withdrawal example. | [Settlement receipts](evidence/settlement/README.md) |
| Can one endorsement stand in for two teams? | The synthetic retrieval example has one qualifying team. The infrastructure and math releases each have three disjoint sets of keys at issuance. | [Buyer acceptance policy](evidence/community/README.md) |

## How the incentives work

**An audit order** reserves 100 simulated points. A pool of 70 is divided among eligible causes. The earliest valid reports for each cause share its allocation. Two reviewers earn 7.5 each per version, up to 30 across the original and repaired releases. Unused funds return to the sponsor.

**A separate usage experiment** meters 11 evaluations plus one free retry. Of 110 simulated points, 88 go to the publisher, 1.5 pay for a math re-audit and 20.5 remain in reserves. The 80/20 split is illustrative. [Follow the money](evidence/economy/README.md).

**Local Subtensor** recorded the validator's miner weights and a commitment to the signed evidence. NetUID 8 on development chain B pooled 101.5 points of work across the launch and re-audit before normalization. The Yuma result at block 9457 is separate from customer accounting. [Chain receipts](evidence/subnet/README.md) · [Rebuild a disposable subnet](subnet/README.md)

All operators belong to one demo team. Keys and processes alone cannot establish independent ownership. The prototype uses three fixed adapters. There are no real TAO payments, public network deployment or measured commercial demand. A scoring discrepancy alone cannot establish intentional cheating.

## Repository guide

The two root Python files launch the web and Streamlit interfaces. For the seven standalone tools, see the [module commands](bounty/README.md#run-from-the-repository-root).

| Area | Start here |
|---|---|
| Audit results | [Evidence index and reproduction commands](evidence/README.md) |
| Local orders and scoring | [Python package guide](bounty/README.md) · [Ledger](bounty/ledger/) · [Audits](bounty/audit/) · [Math](bounty/math500/) |
| Signed HTTP, auditing and settlement | [Transport](subnet/transport.py) · [Market](subnet/market.py) · [Usage](subnet/exchange.py) · [Chain verifier](subnet/proof.py) |
| Interactive workbench | [Server](bounty/desk.py) · [Web client](web/) · [Read-only evidence API](subnet/api.py) |
| Original Streamlit demo | [Entry point](app.py) · [Legacy views](legacy/) · `./start.sh --legacy` |
| Reproducibility | [Tests](tests/) · [Experiment methods](experiment/METHODS.md) · [External studies](evidence/README.md) |
| Presentation | [Slide build](pitch/remotion/README.md) · [Video notes](promo/README.md) |
| Licensing | [MIT](LICENSE) · [Data and third-party notices](NOTICE.md) |
