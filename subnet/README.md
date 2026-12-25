# Benchmark Bounty · Build a Subnet

**Trusted Evaluation for Everyone.**
**EthanXIA** · Track 1 · 数据与模型评估

A buyer specifies what the score should mean. Two challenge miners compete to find a case where the score disagrees with that contract. Two different miners audit the complete version. The validator checks their work, publishes a contribution row and binds the signed evidence to a Subtensor development chain. The buyer receives a versioned report and a revocable certificate with an explicit scope.

**The integrity subnet for the benchmark economy.** Anyone can build. Anyone can challenge. Anyone can prove. Anyone can evaluate. This vision guides the prototype, which currently supports three fixed task adapters, a local operator and simulated payments.

[Measured results and original receipts](../evidence/subnet/README.md) · [Scheduling study](../evidence/infra/README.md) · [Local chain adapter](localchain.py) · [Read-only verifier](proof.py)

**Live demo.** Run `python -m subnet.demo` for a new four-process competition or `python -m subnet.demo --replay` to verify the saved window. The [35-second guide](../evidence/demo/README.md) separates newly signed work from the earlier GPU and Subtensor runs. See the [new-request study](../evidence/utility/README.md) for buyer outcomes and the [two-team check](../evidence/community/README.md) for evidence across orders.

**Who funds the next review?** [A signed market window](../evidence/economy/README.md) connects a sponsor, five simulated consumers and three evaluation products. Eleven metered runs fund a fresh MATH review. A single weight row on local NetUID 8 pools 101.5 points of accepted work. [Separate orders](../evidence/settlement/README.md) demonstrate a failed release, a clean release and a detached withdrawal.

## Run the evidence first

Use Python 3.12 in the root of the repository. The GPU measurement is saved. Verification, peer processes and localnet execution run on CPU.

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements-dev.txt
. .venv/bin/activate
python -m subnet.demo
python -m subnet.demo --replay
python -m subnet.audit
python -m subnet.economy --check
python -m subnet.community --check
python -m subnet.utility.analysis --check
python -m subnet --verify evidence/subnet/localnet.json
python -m subnet --verify evidence/infra/localnet.json
python -m subnet.infra.analysis --check evidence/infra/report.json
python -m pytest -q tests/test_subnet.py tests/test_infra.py tests/test_economy.py tests/test_epoch_boundary.py tests/test_community.py tests/test_utility.py tests/test_demo.py
```

The offline checker replays the signed exchanges, the sealed draw, the version-specific spot checks and the payment rule. It compares the issuer's signed snapshots to the included reader logs. A live comparison with the original chain offers stronger evidence. A different node started from the same genesis produces a different history.

## Global Hackathon modules (`specs`, `node`, `testnet`, `adversarial`)

In addition to the three built-in task adapters and local devnet flow above, four additive modules prepare BenchmarkBounty for custom benchmarks, multi-host Bittensor Testnet operation, and quantitative adversarial review (full summary in [docs/HACKATHON_SUBMISSION.md](../docs/HACKATHON_SUBMISSION.md)):

| Module | Purpose | Example command |
|---|---|---|
| [specs.py](specs.py) | Safe declarative JSON `AuditSpec` SDK (`benchmark-bounty-spec/1`, zero `eval`/`exec`, 3 exact-arithmetic deterministic engines) for custom benchmarks | `python -m subnet --spec examples/specs/tool_call_json_audit.json` |
| [node.py](node.py) | Standalone multi-host TCP `miner` and `validator` daemons reusing v11 signed HTTP auth, `/healthz`, Prometheus `/metrics`, and `--loop` epoch mode | `python -m subnet.node --help` |
| [testnet.py](testnet.py) | Opt-in `bittensor 11.3.11` Testnet adapter with hard mainnet guard (`FINNEY_GENESIS_HASH` check), `preflight`, signed `bb-node/1` discovery, CRv2 `CommitWeights`, and `--burn-uid0-on-zero` | `python -m subnet.testnet preflight --help` · [runbook](../docs/TESTNET_DEPLOY.md) |
| [adversarial.py](adversarial.py) | Deterministic hypergeometric spot-check bounds, `8/8` commit–reveal/auth attack checks, Sybil cap invariance, scaling/payload ceiling, UID-0 burn, and dTAO denominator tables | `python -m subnet.adversarial` · [analysis](../docs/INCENTIVE_ANALYSIS.md) |

Showcase specs live at [tool_call_json_audit.json](../examples/specs/tool_call_json_audit.json) (60 LLM tool-calling rows) and [custom_sla_audit.json](../examples/specs/custom_sla_audit.json) (32 multi-stage SLA rows). All existing boundaries remain unchanged: public Testnet `NetUID` registration requires an operator `tTAO` wallet, mainnet is refused, and customer points remain simulated (`real_tokens: false`).

## Discover a suitable version

```sh
python -m subnet.discovery --need infra
python -m subnet.discovery --need infra --field-evidence
python -m subnet.discovery --need research
```

The first query requests a fixed 32-token serving contract. The second requires field outcomes, which the lab run cannot supply. The third asks for proof validity, which an audit of final numerical answers cannot establish. The [local catalog](discovery.py) accepts only the three built-in task scopes and returns an evidence gap for unsupported requests. A matching certificate is grounds for a pilot. Buyer outcomes, independent operator identities, ongoing revocation distribution and marketplace demand remain unproven.

## Read the verified data

The [JSON snapshot](../evidence/subnet/summary.json) includes keyed orders (`infra`, `math` and `retrieval`), scope limits, accepted claims, point transfers, certificates, raw chain arrays and miner-only shares. The [128 timing rows](../evidence/infra/rows.json) use integer microseconds and one row per request per schedule. `receipt_sha256` hashes the complete file bytes. `commitment_blake2b` is the chain's hash of the signed market section in canonical JSON. Neither field is a live status indicator.

```sh
python -m subnet.api --check
python -m subnet.api --case infra
python -m subnet.api --rows
python -m subnet.api --economy
```

Python callers can import `snapshot()`, `case_detail("infra")` and `infra_rows()` from [subnet.api](api.py). An optional `python -m subnet.api --serve 8521` serves immutable, read-only JSON on loopback. Stop it with Ctrl+C. Available routes include `/v1/summary`, `/v1/cases/infra`, `/v1/cases/math`, `/v1/cases/retrieval`, `/v1/infra/rows` and `/v1/discover/infra?field=1`. Omitting the field flag requests an audit-only match. The endpoint cannot write transactions.

The additional `GET /v1/economy` route and `economic_summary()` expose the [settlement view](../evidence/economy/summary.json). It keeps the separate orders, the funded window and two offline controls distinct. The original `/v1/summary` schema is unchanged.

The optional read-only buyer views are `/v1/community`, `/v1/community?withdrawal=1` and `/v1/utility`. They return the [issuance view](../evidence/community/at-issuance.json), [withdrawal example](../evidence/community/after-notice.json) and [held-out timing study](../evidence/utility/report.json), respectively. The extra checks have no effect on the historical payments.

## Run four real miner processes with no chain

```sh
mkdir -p .scratch
python -m subnet --task vsr-math500 --out .scratch/math.json
python -m subnet --task retrieval-at-2 --out .scratch/retrieval.json
python -m subnet --task inference-deadline --out .scratch/infra.json
python -m subnet --verify .scratch/infra.json
python -m subnet.exchange --demand 5 5 1 --out .scratch/market.json
python -m subnet --verify .scratch/market.json
```

Use a fresh output filename per run. `--seed 0` through `--seed 999` control candidate selection. Each process creates a fresh SR25519 signing key in memory. The parent launches four separate loopback HTTP servers on dynamic ports, which it discovers through private startup pipes. It waits for all four workers to exit. No wallet file, public endpoint, inference API, HTTP relay or network registration is required for this mode. The JSON contains `"chain": null`.

## Start a disposable Subtensor node and repeat the chain experiment

Use a dedicated **Linux x86_64** development machine. We tested Ubuntu 24.04, the fast-runtime binary from the [Rao Foundation Subtensor project](https://github.com/RaoFoundation/subtensor/tree/91ecc5cc1ee943ff2c783c0cca64ef49795f0ad8) and Bittensor SDK 11.3.11. A new state directory is created each time. Start in the repository root. Use a dedicated chain because development administration changes registration settings and global rate limits.

Terminal A needs [crane](https://github.com/google/go-containerregistry/tree/main/cmd/crane), tar and sha256sum. The launcher retrieves one public OCI layer without requiring a Docker daemon. An already downloaded copy can be supplied as an absolute path using `BB_NODE_LAYER`. Both the layer and extracted executable are checked against pinned hashes before execution. Keep the node running through the live checks. Stop it with Ctrl+C when finished. Archive mode retains finalized history and uses disk while running.

```sh
bash subnet/start-localnet.sh 19644
```

Terminal B uses the Python environment above. Wait for block production. The first command creates an actual subnet on this temporary chain and spends only the development authority's fictional allocation. The second command is strictly read-only.

```sh
. .venv/bin/activate
mkdir -p .scratch
python -m subnet --task vsr-math500 --local-port 19644 --out .scratch/new-localnet.json
python -m subnet --verify .scratch/new-localnet.json --live-port 19644 --archive --out .scratch/checked.json
```

Change the task to `retrieval-at-2` or `inference-deadline` to test other contracts. Each chain run registers a fresh subnet and consumes local registration balance. Outputs, NetUIDs, nonce values, certificates and block hashes change. Replaying the signed examples on disk costs no balance.

The writer accepts only `127.0.0.1`, local chain type, the pinned development genesis, the fast runtime and the public Alice authority. No automatic endpoint fallback is configured. It uses public development accounts, a single validator, low-cost CPU PoW enrollment and a direct weight call. It reopens ordinary registration before starting emissions. It stakes 1,000 development units on the fresh validator and does not inject permits, weight storage, Yuma scores or emissions. The application-level commit–reveal applies to **challenge evidence**. The local chain's weight commit–reveal setting is off. No testnet, mainnet, customer escrow, real wallet or token transfer is involved.

The reader checks the name and project identity, hotkey↔UID assignments, weight row, certificate commitment, transaction heights, validator permit and epoch outputs. `--archive` also requires the historical state at both recorded blocks and [decodes all 12 calls](calls.py), including their signers and key arguments. With ordinary pruning, historical state can disappear. Without `--archive` the report gives the count of available historical states separately. A retired validator can have `current_epoch=null`. Its captured epoch is still labeled historical.

## Roles and scoring

| Stage | Who supplies the work | What the validator can check |
|---|---|---|
| Publish | Buyer fixes task, data digest, two grading releases, accepted scope, sample size and budget | Rebuild the supported contract and reject an altered policy |
| Challenge | Two miners privately choose strategies. Each commits to a salted list of at most three cases, then reveals | Recompute the commitment, record digest and disputed decision |
| Audit v1 | Two separately keyed processes independently compute one label per record | Check all labels for agreement. Recompute every reported difference, challenged item and a blind sample of up to 64 rows |
| Repair and audit v2 | Each auditor receives a request bound to its earlier report and the agreed local fix | Re-run both methods, check the new release digest and fresh sampling. Unresolved differences stop certification |
| Settle | Validator constructs a ledger in hundredths of a simulated point | Rebuild the award per cause, audit payments, refunds, zero balance and certificate ID |
| Register evidence | The local validator rechecks the current UID mapping, writes miner weights and a BLAKE2b-256 commitment of the signed order | Read a finalized snapshot and another a full tempo later. Verify actual Incentive and the miner portion of Emission against the paid contributions |

Each request and reply carries an SDK signature, receiver identity, nonce and a body hash. The reply is bound to its precise assignment. The validator precommits separate hidden draws for both versions. Each sample is derived from the corresponding opening and signed reviews. This discourages a miner from predicting the spot checks before submitting. Both auditors and the issuer are controlled by one operator in this prototype. Collusion, censorship and multiple identities remain open risks.

**100 simulated points.** A cause receives its predeclared share of 70. Earliest valid sealed positions win. Simultaneous first claims for the same cause share a single award. Later duplicates, invalid assertions and unavailable challengers earn zero. False reports use up one of the three slots. There is no slashing. Each complete auditor receives 7.5 per release regardless of which version passes. Missing, incomplete or conflicting reviews freeze the entire two-release round before settlement. Unused cause money returns to the buyer. A successful two-release order spends 30 on audits even when nobody wins a bounty.

For a miner with accepted contribution `pᵢ`, the suggested weight is `pᵢ / Σ pⱼ` over paid miners. Refunds and the validator are excluded. A sandbox weight row and a customer's spending have different denominators from total protocol emission. The recorded single-validator runs send about half of total local emission to the validator. Miner percentages in the reports refer only to miners.

Each signed certificate binds the order, evidence transcript, v2 result and ledger. A [signed revocation](market.py) can invalidate that certificate while leaving old transfers intact. A static file cannot discover future revocations by itself. The CLI discards its temporary signing keys on exit. A production revocation registry and issuer key management are outside this demo. All repaired grading policies are agreed in advance. The demo does not dynamically execute third-party code.

## What we reused

| Upstream implementation | What we adopted or changed |
|---|---|
| [Bittensor signed requests](https://www.bittensor.com/docs/guides/signed-requests) and the [archived subnet template](https://github.com/RaoFoundation/bittensor-subnet-template) | The old template uses the retired v10 stack. [Our transport](transport.py) uses v11 HTTP authentication in both directions |
| [Subtensor registration test](https://github.com/RaoFoundation/subtensor/blob/91ecc5cc1ee943ff2c783c0cca64ef49795f0ad8/sdk/python/tests/e2e/test_pow_registration.py) and [validator paths](https://github.com/RaoFoundation/subtensor/blob/91ecc5cc1ee943ff2c783c0cca64ef49795f0ad8/sdk/python/tests/e2e/test_mldsa_validator_paths.py) | We follow the local registration, weight and commitment flows. We keep Yuma enabled, restore registration for [emission eligibility](https://github.com/RaoFoundation/subtensor/blob/91ecc5cc1ee943ff2c783c0cca64ef49795f0ad8/pallets/subtensor/src/coinbase/subnet_emissions.rs) and re-read final state |
| [BitMind GAS](https://github.com/BitMind-AI/bitmind-subnet/tree/5fd96727b8f41d8376348f6dd8a11cd5069bce45) and [Yugos validator](https://github.com/BitMind-AI/yugos/blob/043b33c92100f8541d4619fd4aad7e7ebe950b7b/docs/validator.md) | Separate two types of contribution. Remap keys to current UIDs before assigning weights. Reward reproducible findings and complete reviews |
| [Historical Templar validator](https://github.com/one-covenant/templar/blob/0fefc2ad763cd4cfda080e58267fe562455f3b45/docs/validator.md) | Separate contribution and evaluation. Our bounded workload uses a public record projection and independently rechecked cases |
| [Yuma Consensus](https://www.bittensor.com/docs/internals/consensus) and [local development](https://www.bittensor.com/docs/guides/local-development) | Expose both raw weight rows and measured outputs. A single-authority run demonstrates the execution path only |

The [launcher](start-localnet.sh) uses the Linux amd64 layer from `ghcr.io/raofoundation/subtensor-localnet@sha256:f5f286aaf88edeee7af2d569de61aafb59712f37ae9d3b81c05a245cd4a38a93`. This repository distributes no chain binary or development state.
