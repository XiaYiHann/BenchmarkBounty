# Benchmark Bounty

**Trusted Evaluation for Everyone.**

**The trust layer for AI evaluation.** An open, incentive-driven market for auditing, improving and certifying AI benchmarks.

Bittensor · Track 1 · Build a Subnet · 数据与模型评估 · **EthanXIA**

[![Watch the 60-second Benchmark Bounty demo](promo/reviewer-video.svg)](promo/Benchmark-Bounty.mp4)

**[Watch the 60-second video](promo/Benchmark-Bounty.mp4)** · [Direct MP4](promo/Benchmark-Bounty.mp4?raw=true) · [Video timeline (English)](REVIEWER_GUIDE.md#video-timeline) · [Seven-slide deck](pitch/Benchmark-Bounty-Track1.pdf)

**[Run the MVP](#try-it-locally)** · [Demo setup](evidence/demo/README.md) · [Reviewer guide and evidence](REVIEWER_GUIDE.md) · [Saved demo replay](evidence/demo/replay.json) · [中文提案](PROPOSAL.md) · [中文讲稿](pitch/README.md)

## The problem: who benchmarks the benchmarks?

An AI developer builds a capable agent and wants to sell it as a service. Buyers need reliable evidence that it performs better for their specific needs. Benchmarks provide that evidence — but flawed scoring rules can reward the wrong behavior, penalize correct outputs and distort purchasing decisions.

There is no single benchmark for every kind of intelligence. Infrastructure, coding, mathematics, retrieval and robotics all have different requirements. The opportunity is to make **benchmark integrity itself a market**, so that more useful and trustworthy evaluations can emerge for diverse AI services.

## Our solution: a Benchmark Integrity Subnet

Benchmark Bounty introduces a second level of competition: **AI systems compete on benchmarks; benchmarks compete on their integrity and usefulness.**

A sponsor funds an audit of a versioned benchmark. Challenge miners compete to find reproducible counterexamples. Review miners earn the same fee for finding defects or confirming a repair. A validator checks evidence, deduplicates root causes, settles rewards and issues a scoped, revocable certificate only when the audited version meets the acceptance criteria.

```mermaid
flowchart LR
    A[Publish benchmark and fund audit] --> B[Challenge miners find counterexamples]
    A --> C[Review miners independently audit]
    B --> D[Validator verifies evidence]
    C --> D
    D --> E{Acceptance criteria met?}
    E -->|No| F[Repair and re-audit]
    F --> A
    E -->|Yes| G[Version-bound certificate]
    G --> H[Buyers use certified evaluation]
    H --> I[Usage revenue funds future audits]
    I --> A
```

The prototype implements the audit, settlement, certification and metered usage mechanisms. The revenue-to-audit loop is the proposed economic model, not evidence of real market adoption.

## Why Bittensor?

The long tail of evaluation needs calls for an open market, rather than a single organization defining every benchmark. Bittensor offers a framework for rewarding competing contributions under validator-defined rules. Benchmark Bounty uses that framework to reward verified findings and independent re-audits, not simply high scores or favorable endorsements.

The prototype runs signed miner/validator communication and has recorded miner weights and evidence commitments on a local Subtensor development chain. See the [subnet implementation](subnet/README.md) and [chain receipts](evidence/subnet/README.md).

## The benchmark economy

| Participant | Contribution | Incentive |
|---|---|---|
| Benchmark publisher / audit sponsor | Publish a useful evaluation and fund its audit | Build credibility and offer evaluation services |
| Challenge miner | Discover and substantiate a distinct scoring defect | Earn a bounty for verified findings |
| Review miner | Reproduce the audit and assess the repaired version | Receive the same review fee for a pass or a fail |
| Validator | Verify, deduplicate, settle and certify | Allocate miner weights based on verified work |
| AI service provider / buyer | Demonstrate capability or select the right AI service | Obtain more reliable task-specific evidence |

In the intended market, evaluation usage creates revenue for publishers and reserves for future audits. A paid audit cannot purchase a passing certificate.

## What we built

| Component | Prototype status |
|---|---|
| Benchmark marketplace, bounty board and evidence explorer | Interactive local web application |
| Challenge and review protocol | Four miner processes and one validator; signed evidence and root-cause deduplication |
| Benchmark repair and recertification | Full review of each audited version; revocable certificates and signed settlement receipts |
| Evaluation marketplace economics | Simulated audit rewards, metered usage and funded re-audit |
| Subtensor integration | Local development-chain weight submissions, evidence commitments and recorded Yuma results |
| Cross-domain adapters | AI Infra and MATH-500 with measured/archived data; Retrieval with synthetic data |

**Scope:** This is a working local prototype, not a public subnet deployment or a production marketplace. All operators belong to one demo team, and independent keys do not establish independent real-world ownership. No real TAO payments or measured commercial demand are claimed.

## Why benchmark integrity matters: two real-data examples

- **AI Infrastructure:** A buyer needs 32 tokens by a deadline. A first-token leaderboard favors round-robin scheduling (64 vs. 32 timely first tokens), yet it delivers zero complete prefixes on time, compared with 31 of 64 for serial scheduling. The model, inputs and paired outputs are identical. A different metric changes the buying decision.
- **MATH-500:** A scoring rule falsely rejects equivalent mathematical answers. Of 5,709 eligible archived responses, 84 decisions across nine questions change after correcting the exact-rational scoring rule; all 84 discrepancies are resolved in the audited scope.

These results demonstrate defects or mismatches in evaluation rules, not intentional cheating by a model or service.

## Follow the evidence

| Buyer question | Result | Reproduce |
|---|---|---|
| Did the metric change the winner? | 65 of 128 scheduling decisions changed across 64 paired inputs. Round-robin led 64 to 32 on first tokens. Serial led 31 to 0 on completed prefixes. | [A100 timings](evidence/infra/README.md) |
| Did the new choice help on unseen inputs? | Under load, 16 more complete deliveries in 32 requests, at the cost of 12 fewer timely first tokens. At light load both delivered 8 of 8. | [Held-out study](evidence/utility/README.md) |
| Can equivalent math answers be rejected? | 84 differences across nine questions in 5,709 eligible public responses. The corrected exact-rational rule resolved all 84 in scope. | [MATH-500 audit](evidence/vsr/README.md) · [Changed rows](evidence/vsr/differences.csv) |
| Can paying for an audit guarantee a pass? | The defective version was denied a certificate. A separate clean order passed and has a signed withdrawal example. | [Settlement receipts](evidence/settlement/README.md) |
| Can one endorsement stand in for two teams? | The synthetic retrieval example has one qualifying team. The infrastructure and math releases each have three disjoint sets of keys at issuance. | [Buyer acceptance policy](evidence/community/README.md) |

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

For a concise claim-to-evidence map, video walkthrough and review commands, see the [reviewer guide](REVIEWER_GUIDE.md).
