# Who pays for the next audit?

**Benchmark Bounty · Track 1 · EthanXIA**

A sponsor buys an audit. The audit can fail. Consumers can then pay for individual evaluations on a certified release. A share of each run can pay a different team to revisit an older release. A certificate left on a shelf earns no recurring reward.

[Verified results](summary.json) · [Signed window](window.json) · [First reader](readback.json) · [Second reader](second-read.json) · [Independent orders](../settlement/README.md) · [Code](../../subnet/exchange.py)

## What was executed

One validator and four worker processes used signed Bittensor HTTP requests. All participants, including the five buyer keys, were operated by the demo script. The validator registered a real subnet on an isolated Subtensor development chain. It submitted a contribution row and a commitment, then observed Yuma. All customer balances and payments are simulated points. The receipts establish successful execution under these assumptions. There were no external customers or real token transfers.

### One window, three products

| Product | Work delivered per metered run | Buyers | Review decision | Reserve left |
|---|---|---:|---|---:|
| [AI infrastructure](../infra/README.md) | Count full 32-token prefixes delivered on time. Round-robin 0/64, serial 31/64 | 5 | Freshly audited in this window. Too early to renew | 10 |
| [MATH-500 archive](../vsr/README.md) | Recompute exact numerical equivalence, 4,496/5,709 | 5 | Older certificate. Fresh team audited all 5,709 records | 8.5 |
| [Retrieval fixture](../subnet/archive/retrieval.json) | Two distinct hits in the first two positions, 2/8 synthetic cases | 1 | Below the five-buyer and ten-point thresholds | 2 |

Each buyer signs the window, versioned asset, certificate and price. An evaluation executes the approved v2 grader over **frozen outputs** and verifies the resulting decision digest before charging. One run covers the entire product above. There is no new model inference. Re-grading the same archive for multiple demo users demonstrates metering. Commercial demand for that service is untested.

The sponsor signs the terms and buyer roster. Public keys for the seller, sponsor, buyers, workers and validator must be disjoint. Imported receipts are bound by canonical SHA-256 hashes. A supplying team cannot use its original keys to review or buy its earlier audit. The same four current workers handle both jobs in this window. Different keys do not prove different owners.

### Where all 250 points went

| Entry | Points | Check |
|---|---:|---|
| Opening sponsor budget | 100 | 70 for unique root causes, 30 for two reviewers across two versions |
| Opening customer balances | 150 | 5 × 30 |
| Paid evaluations | 110 | 11 × 10. The twelfth request was a retry and cost zero |
| Publisher share | 88 | 11 × 8 |
| Reserves before review | 22 | 11 × 2 |
| MATH review | 1.5 | Lock 10. Each reviewer earns 0.75. Return 8.5 to the product reserve |
| Closing balances | **250** | Buyers 40 + sponsor 0 + publisher 88 + reserves 20.5 + workers 101.5 |

The 80/20 usage split, price, budget, five-key gate and one review slot are illustrative. All arithmetic uses integer hundredths. Each buyer and asset pair is charged at most once per window. A renewal needs enough unused signed runs and reserve for that specific release. Eligible products are ordered by distinct buyers, prior fraction of changed decisions, available budget and stable task name. Prior disagreement is a risk proxy. A new launch cannot immediately sell itself a second audit. Applied funding IDs cannot start another review in the same window.

The example pools actual miner earnings **before** normalizing. Giving a 1.5-point review equal weight with a 100-point launch would overpay a small order.

| Contributor | Launch | Re-audit | Proposed share | Observed miner Incentive |
|---|---:|---:|---:|---:|
| Challenge 1 | 35 | 0 | 34.4828% | 34.4829% |
| Challenge 2 | 35 | 0 | 34.4828% | 34.4829% |
| Reviewer 1 | 15 | 0.75 | 15.5172% | 15.5171% |
| Reviewer 2 | 15 | 0.75 | 15.5172% | 15.5171% |

**Development chain B, NetUID 8.** The 14 signed worker exchanges produced one row at block 9421 and a BLAKE2b-256 commitment at 9430. Yuma ran at 9457. Block 9473 recorded `Incentive = [0, 22598, 22598, 10169, 10169]`. The validator received about half of total local emission. The shares above use only the miner portion. Service revenue, refunds and reserves do not enter the weight row. Relative weights do not set the absolute level of protocol emissions.

Two clients queried the same node at finalized heights 9481 and 9603. They each inspected two historical states and independently decoded the same 12 extrinsics. The signed observation binds the order and chain data. The reader logs are unsigned supporting records. This run used one validator and one chain authority. No public testnet or mainnet was involved.

## Run it

Use the [repository environment](../../subnet/README.md#run-the-evidence-first). From the project root these commands only read saved evidence.

```sh
python -m subnet.economy --check
python -m subnet --verify evidence/economy/window.json
python -m subnet --verify evidence/economy/empty.json
python -m subnet --verify evidence/economy/withdraw.json
python -m pytest -q tests/test_economy.py tests/test_epoch_boundary.py
```

Run a fresh local market using four worker processes. Use new output filenames on subsequent runs. Counts are the numbers of distinct simulated buyers for infrastructure, math and retrieval in that order. Each ranges from 0 to 16.

```sh
mkdir -p .scratch
python -m subnet.exchange --demand 5 5 1 --out .scratch/market.json
python -m subnet.exchange --demand 0 0 0 --out .scratch/quiet.json
python -m subnet.exchange --demand 5 6 5 --withdraw-launch --out .scratch/withdraw.json
python -m subnet --verify .scratch/market.json
```

* [Zero-demand control](empty.json) has one sponsor-funded launch, zero sales, zero renewals and 100 worker points.
* [Withdrawal and scarcity control](withdraw.json) applies a signed notice before sales. Infrastructure has zero sales. Math has six customers and wins the single slot. Retrieval has five and waits. Existing launch earnings are preserved.

These two controls are offline. The chain-backed window above has no withdrawal. A receipt reflects the signed notices supplied at evaluation time. This release does not distribute later withdrawals or maintain a cross-window identity and payment registry. Anti-collusion, wash-trading resistance, creator attribution across publishers, escrow enforcement and real service margins all require additional work.

For a new development-chain experiment, first [start a disposable Linux node](../../subnet/README.md#start-a-disposable-subtensor-node-and-repeat-the-chain-experiment). Running this pair spends only fictional development funds on that node. A new node creates a different history.

```sh
python -m subnet.exchange --local-port 19644 --out .scratch/new-window.json
python -m subnet --verify .scratch/new-window.json --live-port 19644 --archive --out .scratch/new-reader.json
```

## What comparable subnets suggest

| Public reference | Product design implication |
|---|---|
| [Lium provider terms](https://provider.lium.io/) | Separate the provider's service income from network rewards. The percentages here are our own assumptions |
| [Chutes pricing](https://chutes.ai/pricing) | Make the billable unit explicit. Here it is a delivered grading run over a pinned workload |
| [Targon infrastructure](https://targon.com/) and [Engy verified inference](https://engy.ai/) | Identify which resource or model property a buyer needs checked. A timing audit alone cannot establish either hardware provenance or model identity |
| [Vanta rules](https://www.vantanetwork.io/about) | Publish the scoring contract and distinguish simulated accounts from chain state |
| [Affine miner specification](https://affine.io/llms.txt) | Expose contribution evidence so outsiders can inspect measured outcomes |

**D × I × U** describes the product hypothesis. D asks who would repeatedly pay. I asks whether the grader honors an audited contract. U asks whether choosing by that score improves downstream outcomes. Here D is scripted, I is tested within a named scope, and field U remains `null`. This expression plays no role in computing rewards. No subnet ranking, revenue estimate or uniqueness claim is needed.
