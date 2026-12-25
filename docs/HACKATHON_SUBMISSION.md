# BenchmarkBounty — 2026 Bittensor Global Hackathon Submission

**Track 1: Build a Subnet · Evaluation & Data Integrity · EthanXIA · MIT License**

> **Core Positioning:** The **Integrity & Grading Layer for the Bittensor Ecosystem** — *"Who benchmarks the benchmarks?"*

---

## 1. 60-Second Executive Pitch

A buyer needs **32 complete tokens within 8.403 seconds** (`8,403,088` µs). Running the **same A100 GPU, same Qwen3-8B weights, same 64 paired prompts, and identical 32-token outputs**, a first-token (TTFT) leaderboard picks the round-robin scheduler — which delivers **0 / 64** complete prefixes on time. The serial scheduler delivers **31 / 64**. **65 of 128 scheduling decisions flip** purely because the grading rule measured the wrong thing ([A100 evidence](../evidence/infra/README.md)).

When a Bittensor subnet scores models with a broken metric, emissions reward the wrong miners. **BenchmarkBounty** turns benchmark auditing into a verifiable subnet protocol:

1. **Sponsors** publish a signed contract (data digest, `v1`/`v2` grading rules, priced root causes, sample size `k`, and escrow budget).
2. **Challengers** compete via commit–reveal to submit reproducible counterexamples within a capped 3-slot budget.
3. **Auditors** run independent deterministic grading implementations over all `N` rows — earning the **same fee** for catching a defect or confirming a fix.
4. **Validators** enforce exact full-vector agreement between auditors, independently recompute `disputed | challenged | blind random sample` (precommitted draw entropy), settle strictly conserved payouts (`70%` cause bounty pool / `30%` dual-release audit fees), issue a revocable certificate, and bind weights + a `BlakeTwo256` receipt commitment on Subtensor.

In 60 seconds, a judge can run a fresh 4-process signed competition (`make demo`), audit a custom JSON LLM tool-calling contract (`make spec-demo`), reproduce the adversarial attack & economic report (`make adversarial`), or explore the bilingual EN/中文 workbench (`./start.sh` or `docker compose up workbench`).

---

## 2. Track 1 Judging Criteria Scorecard

| Official Criterion | Weight | Verified Modules, Tests & Artifacts | Exact Command / Check |
|---|---:|---|---|
| **Incentive Mechanism Design** | **30%** | Separate discovery (`70% / m` per cause, earliest sealed slot wins, tie split via exact `divmod`) vs. full-release review (`30%`, `7.5` pts/auditor/version); freeze-on-disagreement (`0` payout, `0` cert, `0` weights); usage-funded renewal reserves; Affine-style UID-0 burn analysis; slashing & reputation-decay sensitivity — [`subnet/market.py`](../subnet/market.py), [`subnet/exchange.py`](../subnet/exchange.py), [`subnet/adversarial.py`](../subnet/adversarial.py), [`docs/INCENTIVE_ANALYSIS.md`](INCENTIVE_ANALYSIS.md) | `make adversarial` · `python -m subnet.economy --check` · `pytest -q tests/test_adversarial.py tests/test_economy.py` |
| **Technical Execution** | **25%** | Bittensor v11.3.11 bidirectional signed HTTP auth ([`subnet/transport.py`](../subnet/transport.py)), safe declarative JSON `AuditSpec` SDK with 3 independent deterministic engines and zero `eval`/`exec` ([`subnet/specs.py`](../subnet/specs.py)), standalone multi-host TCP daemons with `/healthz`, `/metrics`, `--loop` ([`subnet/node.py`](../subnet/node.py)), bilingual EN/中文 workbench with interactive `Security & Economics` (`/api/security`, `/v1/adversarial`) and `Custom SDK Playground` (`/api/specs`, `POST /api/specs/run`, `/v1/specs`) sub-tabs + SVG badges ([`bounty/desk.py`](../bounty/desk.py), [`subnet/api.py`](../subnet/api.py), [`web/`](../web/)), CI + Docker ([`.github/workflows/ci.yml`](../.github/workflows/ci.yml), [`Dockerfile`](../Dockerfile), [`docker-compose.yml`](../docker-compose.yml)) | `make check` · `make spec-demo` · `pytest -q tests/test_specs.py tests/test_testnet_node.py tests/test_desk.py` |
| **Market Relevance** | **15%** | Real failure studies: A100 Qwen3-8B `65/128` scheduling flip (`0/64 → 31/64`) with `+16` held-out deliveries under load ([`evidence/infra/README.md`](../evidence/infra/README.md), [`evidence/utility/README.md`](../evidence/utility/README.md)), `84 → 0` MATH-500 grading errors across 5,709 public responses ([`evidence/vsr/README.md`](../evidence/vsr/README.md)), plus 60-row LLM tool-calling JSON equivalence showcase ([`examples/specs/tool_call_json_audit.json`](../examples/specs/tool_call_json_audit.json)) and 32-row multi-stage SLA spec ([`examples/specs/custom_sla_audit.json`](../examples/specs/custom_sla_audit.json)) | `python -m subnet.api --check` · `python -m subnet.utility.analysis --check` · `python -m subnet.audit` |
| **Scalability & Economic Sustainability** | **10%** | `O(k + \|D\|)` validator work vs. `2N` dual-auditor pass (`178.4×` reduction on clean `v2` at `N = 5,709`; `3,125.0×` at `N = 100,000`), exact `131,072`-byte wire ceiling quantified (`130,739` clean rows), pooled epoch weights preventing `2.09×` small-order inflation on NetUID 8, strict separation of customer points / miner weights / emission denominators, usage-funded re-audit breakeven (`5` evals unlock first renewal; `0.75` steady-state evals/clean renewal) — [`docs/INCENTIVE_ANALYSIS.md`](INCENTIVE_ANALYSIS.md), [`evidence/economy/README.md`](../evidence/economy/README.md) | `python -m subnet.adversarial --json` · `python -m subnet.discovery --need infra` |
| **Suitability for Bittensor** | **10%** | Native `bittensor==11.3.11` client & signed HTTP auth, archived local Subtensor Yuma proof on NetUID 8 block `9457` (`101.5` pooled miner points, `34.48/34.48/15.52/15.52%` miner pool, `50/50` local validator/miner emission), Testnet adapter with hard mainnet guard (URL + `FINNEY_GENESIS_HASH`), signed `bb-node/1` endpoint commitments, live hotkey→UID remapping, CRv2 `CommitWeights` auto-detection, `--burn-uid0-on-zero`, and operator runbook — [`subnet/testnet.py`](../subnet/testnet.py), [`subnet/proof.py`](../subnet/proof.py), [`docs/TESTNET_DEPLOY.md`](TESTNET_DEPLOY.md), [`evidence/subnet/README.md`](../evidence/subnet/README.md) | `python -m subnet --verify evidence/economy/window.json` · `python -m subnet.testnet preflight --help` |
| **Go-to-Market** | **10%** | Serving reward-paying Bittensor subnets and AI benchmark maintainers via drop-in JSON `AuditSpec` contracts, read-only snapshot API ([`subnet/api.py`](../subnet/api.py)), embeddable SVG certificate badges (`GET /badge/<case>.svg`), buyer quorum acceptance policy ([`evidence/community/README.md`](../evidence/community/README.md)), and clear non-overclaimed wedge (see Section 4) | `./start.sh` · `python -m subnet.community --check` · `python -m subnet.api --serve 8521` |

---

## 3. Originality & Prior-Work Disclosure (HackQuest Compliance)

To comply cleanly with HackQuest originality and prior-work rules, we explicitly separate the prior Ideathon baseline from the engineering deliverables built for the **2026 Bittensor Global Hackathon**.

### Prior-Work Baseline: 2026-12-13 Proof of Intelligence Ideathon (`811d4d7`)
- Three hardcoded task adapters (`vsr-math500`, `retrieval-at-2`, `inference-deadline`).
- Archived A100 Qwen3-8B scheduling study, held-out utility study, MATH-500 5,709-row audit, and signed market/settlement proofs.
- Local Alice Subtensor devnet proofs (including NetUID 8, Yuma block `9457`) and read-only verifier (`subnet/localchain.py`, `subnet/proof.py`, `subnet/api.py`).
- Initial Chinese-only interactive web workbench (`bounty/desk.py`, `web/`) and legacy Streamlit prototype (`app.py`, `legacy/`).

### New Deliverables Built for 2026 Bittensor Global Hackathon (`811d4d7..HEAD`)
1. **Safe Declarative JSON `AuditSpec` SDK** ([`subnet/specs.py`](../subnet/specs.py), [`subnet/tasks.py`](../subnet/tasks.py), [`subnet/discovery.py`](../subnet/discovery.py), [`subnet/__main__.py`](../subnet/__main__.py), [`tests/test_specs.py`](../tests/test_specs.py)):
   - `benchmark-bounty-spec/1` schema with strict type/depth/64 KB cap/finite-number/no-duplicate-key validation and canonical SHA-256 `spec_digest`.
   - Zero `eval()`, `exec()`, `compile()`, or user regexes.
   - Three independent deterministic rule engines (`canonical`, `structural`, `reference`) using exact `Fraction` / `Decimal` arithmetic so valid specs never freeze on float rounding.
   - Two new showcase specs: [`examples/specs/tool_call_json_audit.json`](../examples/specs/tool_call_json_audit.json) (60 LLM tool-calling rows, 18 diffs across 3 roots, `changes = [18, 0]`) and [`examples/specs/custom_sla_audit.json`](../examples/specs/custom_sla_audit.json) (32 multi-stage inference SLA rows, 14 diffs across 2 roots, `changes = [14, 0]`).
2. **Standalone Multi-Host TCP Daemons + Bittensor v11 Testnet Layer** ([`subnet/node.py`](../subnet/node.py), [`subnet/testnet.py`](../subnet/testnet.py), [`docs/TESTNET_DEPLOY.md`](TESTNET_DEPLOY.md), [`tests/test_testnet_node.py`](../tests/test_testnet_node.py)):
   - Independent `python -m subnet.node miner` and `validator` TCP daemons reusing Bittensor v11 bidirectional signed HTTP auth (zero OS pipe discovery), `/healthz`, lightweight Prometheus `/metrics`, graceful `SIGTERM`/`SIGINT` shutdown, and continuous `--loop --interval <sec>` epoch mode.
   - `bittensor 11.3.11` Testnet integration with hard mainnet guard (`MainnetGuardError` + `FINNEY_GENESIS_HASH` check), `preflight`, signed `bb-node/1` commitment discovery, live hotkey→UID remapping, CRv2 `CommitWeights` auto-handling, `--burn-uid0-on-zero`, and read-only `verify`.
3. **Deterministic Adversarial Security & Economic Sustainability Suite** ([`subnet/adversarial.py`](../subnet/adversarial.py), [`docs/INCENTIVE_ANALYSIS.md`](INCENTIVE_ANALYSIS.md), [`tests/test_adversarial.py`](../tests/test_adversarial.py)):
   - Exact hypergeometric blind spot-check detection bounds (`math.comb` / `Fraction`), 6/6 single-dishonest-auditor catch proof, 8/8 commit–reveal & HTTP auth attacks blocked (`0.00` pts payout), Sybil duplicate-cause cap invariance + `M/(M+1)` tie-split dilution quantification, spam exhaustion + slashing/reputation-decay sensitivity, `O(k + |D|)` vs. `2N` scaling + 128 KiB payload ceiling, UID-0 burn analysis, and denominator-separated dTAO tables.
4. **Bilingual EN/中文 Taostats-Grade Workbench** ([`bounty/desk.py`](../bounty/desk.py), [`subnet/api.py`](../subnet/api.py), [`web/`](../web/), [`tests/test_desk.py`](../tests/test_desk.py), [`tests/test_subnet.py`](../tests/test_subnet.py)):
   - Complete `EN / 中文` switch (`?lang=en|zh` and `localStorage`), 3-segment `Protocol` console: `Overview & Proofs` (6-stage interactive stepper via `GET /api/protocol`, cryptographic provenance cards with `BLAKE2b-256`, `SHA-256`, SS58 short-keys, explicit evidence-tier badges, and copyable CLI cards), `Security & Economics` (`GET /api/security` + read-only `subnet.api` `GET /v1/adversarial` — 8/8 attack matrix, exact hypergeometric blind spot-check SVG curve, Sybil cap invariance, and UID-0 burn panels), and `Custom SDK Playground` (`GET /api/specs`, `POST /api/specs/seal`, `POST /api/specs/run` + read-only `subnet.api` `GET /v1/specs` — live validated in-memory signed audit with diff table).
   - Embeddable SVG badges (`GET /badge/<case>.svg`), microsecond latency timeline bars for `inference-deadline`, and clickable MATH-500 exact rational trace drawer.
5. **Production Developer Experience**:
   - [`Dockerfile`](../Dockerfile), [`.dockerignore`](../.dockerignore), [`docker-compose.yml`](../docker-compose.yml) (non-root `bounty` user, `/health` checks, hotkey-only `:ro` Testnet miner template keeping `coldkey` offline), [`.github/workflows/ci.yml`](../.github/workflows/ci.yml), updated [`Makefile`](../Makefile), [`README.md`](../README.md), and [`subnet/README.md`](../subnet/README.md).

---

## 4. Go-to-Market & Bittensor-Native Wedge

**Why subnets and benchmark teams need this first:** Every reward-paying AI subnet (inference, coding, agentic tool-calling, and evaluation subnets) burns real emissions if its grading rule flips rankings or accepts formatting false negatives. Auditing a metric once before scaling emissions is orders of magnitude cheaper than paying miners to optimize the wrong objective.

| Segment | Pain Point | Drop-In Wedge | Proof Artifact |
|---|---|---|---|
| **Reward-paying Bittensor subnets** (inference, coding, agent, eval) | Metric bugs misallocate emissions across miners; single-team checks invite disputes | Declarative JSON `AuditSpec` + standalone validator/miner daemons + CRv2/UID-0 burn | [`subnet/specs.py`](../subnet/specs.py), [`subnet/node.py`](../subnet/node.py), [`docs/TESTNET_DEPLOY.md`](TESTNET_DEPLOY.md) |
| **AI benchmark maintainers & eval teams** | Equivalent answers rejected (e.g., LaTeX fractions, JSON key order) or latency SLAs mis-scored | Local CI audit (`make spec-demo`), read-only JSON API (`subnet.api`), embeddable SVG certificate badges (`GET /badge/<case>.svg`) | [`examples/specs/tool_call_json_audit.json`](../examples/specs/tool_call_json_audit.json), [`bounty/desk.py`](../bounty/desk.py) |
| **Evaluation buyers & model selectors** | No portable proof tying a leaderboard claim to dataset hashes, scope limits, or revocations | Signed receipts verified offline via `subnet.proof` + two-team acceptance checks | [`evidence/community/README.md`](../evidence/community/README.md), [`evidence/settlement/README.md`](../evidence/settlement/README.md) |

**Economic loop (modeled on simulated points, not yet live revenue):** Open-source `AuditSpec` adoption lowers integration friction; launch audits reserve `100` simulated points (`70` bounty / `30` dual-release audit); certified products fund ongoing renewals via a `20%` usage reserve (`5` evaluations at `10` pts unlock the first renewal; clean renewals return `8.5` of `10` pts, so steady-state burn is `0.75` evals per clean re-audit).

---

## 5. Honest Scope & Non-Claims

| Status | Item | Exact Evidence / Boundary |
|---|---|---|
| **Live-Verified Today** | Automated verification & test suite | `247` pytest tests + all `8` repository/evidence checks pass (`make check` on `main`, plus CI YAML & Compose validation) |
| **Live-Verified Today** | Real GPU & public benchmark studies | A100 Qwen3-8B `65/128` scheduling flip (`0/64 → 31/64`), held-out `+16` deliveries at load 8 (`Δ=0` at load 2), MATH-500 `84 → 0` across `5,709` public responses |
| **Live-Verified Today** | Local Subtensor Yuma consensus | Archived NetUID 8 block `9457` (`101.5` pooled miner points; `50%` validator / `50%` miners local emission) verified offline via `subnet.proof` |
| **Live-Verified Today** | Deterministic adversarial & economic bounds | `8/8` commit–reveal/auth attacks blocked, `6/6` single-auditor dishonesty caught, `61.48%` pure blind spot-check on MATH-500 at `k=64` (`k=199/303` for 95/99%; `100%` with 1 honest challenger), `100%` budget conservation across Sybil counts `M=1..16` |
| **Live-Verified Today** | Multi-host TCP & declarative SDK E2E | 4 standalone TCP `subnet.node miner` processes + `validator` receipt verified by `subnet.proof`; both showcase `AuditSpec` JSONs pass full 4-process signed HTTP rounds + `--verify` |
| **Remaining / NOT Claimed** | Public Bittensor Testnet `NetUID` | Code and runbook are complete ([`docs/TESTNET_DEPLOY.md`](TESTNET_DEPLOY.md)); live public Testnet registration requires an operator wallet funded with `tTAO` |
| **Remaining / NOT Claimed** | Mainnet / real TAO payments | Hard mainnet guard refuses `finney` / mainnet; all ledgers use simulated points (`real_tokens: false`) |
| **Remaining / NOT Claimed** | Sybil-proof human identity | Disjoint SR25519 keys and processes prove cryptographic separation only — **not** distinct real-world operators; simultaneous slot-0 tie-split dilution (`M/(M+1)`) requires registration burn/stake cost |
| **Remaining / NOT Claimed** | Slashing & reputation decay enforcement | Current code enforces the 3-slot cap (`bond = 0%`, `gamma = 1.0`); bond/decay curves in [`docs/INCENTIVE_ANALYSIS.md`](INCENTIVE_ANALYSIS.md) are governance sensitivity models |
| **Remaining / NOT Claimed** | Commercial revenue & Nash equilibrium | Zero measured paid customer demand, zero live dTAO alpha liquidity, and no unproven Nash equilibrium claim |
| **Remaining / NOT Claimed** | Arbitrary untrusted code execution | `AuditSpec` is strictly declarative JSON; dynamic execution of third-party Python evaluators is intentionally excluded |

---

## 6. Quick Judge Verification Commands

```sh
# 1. Install dependencies (Python 3.12 + uv)
make setup

# 2. Run the full verification & test gate (8 checks + pytest suite)
make check

# 3. Run a fresh 4-process signed competition (CPU, no wallet, no chain)
make demo

# 4. Run a declarative JSON AuditSpec competition (LLM tool-calling, 60 rows)
make spec-demo

# 5. Reproduce the deterministic adversarial security & economics report
make adversarial

# 6. Verify archived local Subtensor receipts offline (NetUID 8 pooled window + NetUID 6 MATH-500)
.venv/bin/python -m subnet --verify evidence/economy/window.json
.venv/bin/python -m subnet --verify evidence/subnet/localnet.json

# 7. Launch the bilingual EN/中文 workbench (or via Docker)
./start.sh
# or: docker compose up --build workbench
```

Supporting deliverables: [60-second video](../promo/Benchmark-Bounty.mp4) · [Seven-slide deck](../pitch/Benchmark-Bounty-Track1.pdf) · [35-second demo guide](../evidence/demo/README.md) · [Chinese proposal](../PROPOSAL.md) · [Full repository README](../README.md).
