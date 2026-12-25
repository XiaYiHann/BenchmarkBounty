# BenchmarkBounty — Adversarial Security & Economic Sustainability Analysis

**Track 1: Build a Subnet · 2026 Bittensor Global Hackathon**

> **Reproducibility & Epistemic Scope.** Every number in this document is generated deterministically by [`subnet/adversarial.py`](../subnet/adversarial.py) (`python -m subnet.adversarial` / `python -m subnet.adversarial --json`, schema `benchmark-bounty/adversarial/v1`, report digest prefix `7b5047dbe3956fca`) executing directly against the repository's real protocol code: [`subnet/market.py`](../subnet/market.py), [`subnet/tasks.py`](../subnet/tasks.py), [`subnet/exchange.py`](../subnet/exchange.py), [`subnet/transport.py`](../subnet/transport.py), and [`bounty/ledger/rewards.py`](../bounty/ledger/rewards.py). All customer balances and order points are **simulated units** (`hundredths of one simulated point`). Bittensor Yuma / dTAO emission shares are kept in strictly separate denominators. No real mainnet TAO revenue, unproven Nash equilibrium, or Sybil-proof human identity is claimed.

---

## 1. Mechanism Overview & Accounting Architecture

BenchmarkBounty separates **defect discovery** from **full-release auditing** across a deterministic 6-stage validator protocol:

1. **Publish (`tasks.contract`)**: A sponsor fixes the benchmark manifest (`records_sha256`, `v1`/`v2` grader digests, priced root causes `m`), sample size `k = min(64, N)`, per-challenger cap `max_reports = 3`, distinct worker registry (`{"1", "2", "3", "4"}`), and precommitted validator draw hashes `draw_commitments[v] = SHA256(draws[v])`.
2. **Commit–Reveal Challenge (`market.validate_round`)**: Challengers (`UID 1, 2`) commit to salted reports via `commitment(scope, uid, reveal) = SHA256({"scope": scope, "uid": uid, "reveal": reveal})`, then reveal only after all commit responses close.
3. **Dual Independent Audit v1 (`market.check_reviews`)**: Auditors (`UID 3, 4`) execute distinct grading implementations (`("cross", "symbolic")` for `vsr-math500` and `retrieval-at-2`; `("delivery_time", "remaining_budget")` for `inference-deadline`) over all `N` rows. The validator checks **exact full-vector equality** (`labels_3 == labels_4`) and independently recomputes `reference(task, row)` on `disputed | challenged | samples`, where `samples` is drawn uniformly without replacement from `SHA256({scope, version, draws[v], signed_reviews})`.
4. **Repair Gate & Audit v2**: For two-version orders, `v2` opens only if `v1` has unresolved causes, bound to the exact `v1` audit hashes and `v2` grader digest.
5. **Conserved Settlement (`market.allocation`)**: Inside a 100-point simulated order (10,000 integer hundredths):
   - **70% Bounty Pool (`70 / m` per priced root cause)**: Earliest valid sealed slot wins; simultaneous slot ties share that root's fixed quota via exact integer `divmod`. Later claims are `"duplicate"` (`0` pts). Unclaimed causes refund to the sponsor.
   - **30% Audit Fee (`7.5` pts per auditor per version)**: Paid identically for confirming a clean release or catching a defect; **0 payout, 0 certificate, and 0 weight emission** if auditors disagree or drop out (`FrozenRound`).
6. **Usage-Funded Re-Audit & Weight Pooling (`subnet/exchange.py`)**: Metered runs on certified `v2` releases split `10.0` simulated points into `8.0` pts (80%) creator income and `2.0` pts (20%) product re-audit reserve. Once at least `5` distinct buyer keys and `10.0` pts of reserve accumulate, a single-version `v2` renewal audit runs (`1.50` pts paid to the two auditors; `8.50` pts returned to the reserve). Across orders in an epoch window, `exchange.contributions()` **pools integer miner earnings before normalizing** into relative miner weights.

### Strict Denominator Separation

Customer accounting and Bittensor consensus emissions are **never mixed**:

| Accounting Layer | Denominator | Archived Localnet NetUID 8 Proof | Mainnet / dTAO Status |
|---|---|---|---|
| **Customer Order & Usage Ledger** | Simulated points (integer hundredths); opening = closing = `250.0` pts in [`evidence/economy/summary.json`](../evidence/economy/summary.json) | Miners `101.5`, Publisher `88.0`, Reserves `20.5`, Buyers `40.0`, Sponsor `0.0` | Simulated demo units (`real_tokens = false`); commercial pricing untested |
| **Validator Weight Row** | Sum of paid miner points only (`refunds` and `validator` excluded) | `34.4828% / 34.4828% / 15.5172% / 15.5172%` (`35, 35, 15.75, 15.75` over `101.5`) | Relative shares of the subnet's **miner pool only** |
| **Bittensor Subnet Emission** | Total subnet block emission (validator + miner [+ owner under dTAO]) | Observed NetUID 8 Yuma block `9457`: `50.0%` validator / `50.0%` miners (`Incentive = [0, 22598, 22598, 10169, 10169]`) | Reference dTAO split (`41%` miners / `41%` validators / `18%` owner) is **not observed on mainnet** here; relative weights do not fix absolute TAO/USD value |

---

## 2. Threat Model & Proven Protocol Defenses

We evaluate an adversary controlling one or more miner hotkeys (challengers or auditors) or attempting transcript manipulation, while assuming an honest validator executes `subnet/market.py` and holds a private precommitted draw seed until after reviews are signed.

| Threat Vector | Code Enforcement Point | Verification Result (`subnet.adversarial`) | Proven vs. Open Boundary |
|---|---|---|---|
| **Single lazy / dishonest auditor** | `market.check_reviews` (`labels_3 == labels_4`) | **6/6 (100.0%)** caught across `vsr-math500`, `inference-deadline`, `retrieval-at-2` (both rubber-stamp and 1-bit stealth) -> `FrozenRound("Disputed audit")`, `0` pts | **Proven** whenever >= 1 of 2 auditors is honest |
| **Dual colluding lazy auditors** | `market.check_reviews` (`disputed \| challenged \| samples`, precommitted draw entropy) | `inference-deadline`: **20/20 (100.0%)**; `vsr-math500` + 1 honest challenger: **20/20 (100.0%)**; `vsr-math500` (0 honest challengers): **115/200 (57.50% empirical vs. 61.48% exact)** | **Quantified gap** under full 4-miner collusion at `k=64` (see Section 3.1) |
| **Commit-reveal front-running / tampering** | `market.validate_round`, `market.allocation`, `transport.receive` | **8/8 (100.0%)** attacks blocked with `0.00` pts payout (`altered_salt`, `payload_swap_frontrun`, `replayed_commitment_cross_uid`, `swapped_record_digest`, `out_of_order_reveal`, `phase_timestamp_overlap`, `forged_draw_opening`, `http_nonce_replay`) | **Proven** under SR25519 + SHA-256 assumptions |
| **Sybil duplicate-cause flooding** | `market.allocation` (`divmod` per root), `bounty/ledger/rewards.py` (`post` unique `ref`) | Total payout strictly conserved at `70.0/m` pts for all `M` in `{1, 2, 4, 8, 16}`; `0.00` cross-cause leakage; solo per-Sybil ROI strictly `1/M` | **Open tie-split dilution**: against 1 honest miner in slot 0, `M` Sybils capture `M/(M+1)` of that root's fixed pool (Section 3.3) |
| **Spam / false-challenge flooding** | `tasks.LIMIT = 3`, `market.validate_round`, `bounty/ledger/service.py` | 3 false reports earn `0.00` pts; slot-0 waste loses race (`0.00` vs. `70.00` pts); 4-report overflow rejected in both `market` and `ledger`; max `6` validator checks induced on `v1`, `0` on `v2` | **Open**: zero slashing (`bond = 0%`) and no reputation decay (`gamma = 1.0`) in current code (Section 3.4) |
| **Small-order weight hijacking** | `exchange.contributions()` (pool integer earnings before normalizing) | NetUID 8 (`100` + `1.5` pts): auditor weight held at `15.52%` vs. `32.50%` naive per-order average (**2.09x** inflation prevented) | **Proven** inside a single clearing window |
| **Auditor dropout / disagreement** | `market.validate_round`, `market.check_reviews` | **4/4** auditor fault cases freeze cleanly (`0.00` pts, `cert=False`, `weights={}`); challenger dropout settles cleanly | **Open**: 2-of-2 unanimity prioritizes safety over liveness; unearned challenger refunds inflate remaining auditor weights `3.33x` without UID-0 burn (Section 4.3) |

---

## 3. Quantitative Detection, Commit–Reveal & Sybil Bounds

### 3.1 Blind Spot-Check Hypergeometric Detection Bounds

When **both auditors collude** to submit identical fabricated labels with `d` hidden errors out of `N` records and **zero honest challengers** flag any of those `d` rows, the validator's blind without-replacement sample of size `k` catches the cartel with exact hypergeometric probability:

$$P_{\text{detect}}(N, d, k) = 1 - \frac{\binom{N - d}{k}}{\binom{N}{k}}$$

Computed with exact integer arithmetic (`math.comb` / `fractions.Fraction`) in `subnet/adversarial.py`:

| Regime | `N` | `d` | Defect Rate | `k` | Exact `P(detect)` | Escape `1 - P` | `k` for 95% | `k` for 99% | `k(99%) / N` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`vsr-math500` (real v1)** | 5,709 | 84 | 1.471% | 64 | **61.48%** | 38.52% | **199** | **303** | 5.31% |
| `vsr-math500` (1-bit stealth) | 5,709 | 1 | 0.018% | 64 | 1.12% | 98.88% | 5,424 | 5,652 | 99.00% |
| `vsr-math500` (sparse `d=10`) | 5,709 | 10 | 0.175% | 64 | 10.67% | 89.33% | 1,477 | 2,106 | 36.89% |
| **`inference-deadline` (real v1)** | 128 | 65 | 50.781% | 64 | **100.00%** | 0.00% | **5** | **7** | 5.47% |
| `inference-deadline` (1-bit stealth) | 128 | 1 | 0.781% | 64 | 50.00% | 50.00% | 122 | 127 | 99.22% |
| **`retrieval-at-2` (real v1)** | 8 | 4 | 50.000% | 8 | **100.00%** | 0.00% | **4** | **5** | 62.50% |
| Medium bench (1% defect) | 1,000 | 10 | 1.000% | 64 | 48.55% | 51.45% | 258 | 368 | 36.80% |
| Medium bench (5% defect) | 1,000 | 50 | 5.000% | 64 | 96.64% | 3.36% | 57 | 86 | 8.60% |
| Large bench (1% defect) | 10,000 | 100 | 1.000% | 64 | 47.55% | 52.45% | 294 | 448 | 4.48% |
| X-Large bench (1% defect) | 50,000 | 500 | 1.000% | 64 | 47.46% | 52.54% | 298 | 457 | 0.91% |
| XX-Large bench (1% defect) | 100,000 | 1,000 | 1.000% | 64 | 47.45% | 52.55% | 298 | 458 | 0.46% |

**Key quantitative takeaways:**
1. **Honest-peer guarantee (100%)**: If *either* auditor is honest, `labels_3 == labels_4` catches **100%** of single-auditor dishonesty — even a 1-bit stealth tamper on `N = 5,709` (`6/6` protocol runs verified).
2. **Pigeonhole guarantee on `inference-deadline`**: Because `N - d = 63 < k = 64`, even a colluding dual-auditor cartel with zero honest challengers is caught with probability **1.0000** (`20/20` protocol trials).
3. **Challenger-auditor coupling closes the `vsr-math500` gap**: On `vsr-math500` (`N = 5,709, d = 84, k = 64`), pure blind spot-checking catches **61.48%** (`115/200` = `57.50%` across 200 deterministic protocol seeds). Adding **one honest challenger** (`tasks.investigate(MATH, "round_robin", 0, "v1")`) raises detection to **100.00%** (`20/20` trials) because `market.check_reviews()` deterministically recomputes every challenged row. To achieve >= 95% or >= 99% detection *without* relying on any honest challenger, `sample_size` should scale to `k = 199` (3.49% of `N`) or `k = 303` (5.31% of `N`) — or `k ~ 300–460` at 1% defect density for arbitrarily large `N` (because hypergeometric detection at fixed defect rate depends almost entirely on `k`, not `N`).

### 3.2 Commit–Reveal Anti-Front-Running & Integrity Results

Executed directly against a verified SR25519-signed `retrieval-at-2` round (baseline payout `{"1": 35.0, "2": 35.0, "3": 15.0, "4": 15.0}`):

| Attack Case | Target | Enforced By | Blocked? | Attacker Payout | Protocol Outcome |
|---|---|---|---:|---:|---|
| `altered_salt` | UID 1 | `market.validate_round` | Yes | `0.00` pts | `Invalid opening` |
| `payload_swap_frontrun` | UID 2 | `market.validate_round` | Yes | `0.00` pts | `Invalid opening` |
| `replayed_commitment_cross_uid` | UID 2 | `market.validate_round` (`uid`-bound hash) | Yes | `0.00` pts | `Invalid opening` |
| `swapped_record_digest` | UID 1 | `market.allocation` | Yes | `0.00` pts | `rejected` |
| `out_of_order_reveal` | Round | `market.validate_round` | Yes | `0.00` pts | `Incomplete or reordered round` |
| `phase_timestamp_overlap` | UID 1 | `market.validate_round` | Yes | `0.00` pts | `A phase was opened before its dependencies completed` |
| `forged_draw_opening` | Validator | `market.validate_round` | Yes | `0.00` pts | `Draw opening differs from precommitment` |
| `http_nonce_replay` | UID 1 | `transport.receive` (`InMemoryNonceStore`) | Yes | `0.00` pts | `ReplayedRequest` |

### 3.3 Sybil Duplicate-Cause Invariance & Tie-Split Dilution

In both [`subnet/market.py`](../subnet/market.py) (`allocation`, cross-checked bit-for-bit at `M = 2`) and [`bounty/ledger/rewards.py`](../bounty/ledger/rewards.py) (`post` unique `ref` check rejecting duplicate root payouts with `ValueError`), total bounty allocated to any priced root cause is fixed at `Q = 70 / m` simulated points.

| Budget Regime | Sybils `M` | Solo Total Payout | Unclaimed Refund | Mean Payout / Sybil | Solo Per-Sybil ROI (`1/M`) | Honest Share vs. `M` Sybils (`1/(M+1)`) | Sybil Coalition Share (`M/(M+1)`) | Marginal Sybil Breakeven Cost `Q/(M(M+1))` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Single-cause** (`m=1`, `Q=70.0`) | 1 | `70.00` | `0.00` | `70.0000` | `1.0000` | 50.00% | 50.00% | `35.0000` pts |
| Single-cause (`m=1`, `Q=70.0`) | 2 | `70.00` | `0.00` | `35.0000` | `0.5000` | 33.33% | 66.67% | `11.6667` pts |
| Single-cause (`m=1`, `Q=70.0`) | 4 | `70.00` | `0.00` | `17.5000` | `0.2500` | 20.00% | 80.00% | `3.5000` pts |
| Single-cause (`m=1`, `Q=70.0`) | 8 | `70.00` | `0.00` | `8.7500` | `0.1250` | 11.11% | 88.89% | `0.9722` pts |
| Single-cause (`m=1`, `Q=70.0`) | 16 | `70.00` | `0.00` | `4.3750` | `0.0625` | 5.88% | 94.12% | `0.2574` pts |
| **Multi-cause** (`m=2`, `Q=35.0`) | 1 | `35.00` | `35.00` | `35.0000` | `1.0000` | 50.00% | 50.00% | `17.5000` pts |
| Multi-cause (`m=2`, `Q=35.0`) | 2 | `35.00` | `35.00` | `17.5000` | `0.5000` | 33.33% | 66.67% | `5.8333` pts |
| Multi-cause (`m=2`, `Q=35.0`) | 4 | `35.00` | `35.00` | `8.7500` | `0.2500` | 20.00% | 80.00% | `1.7500` pts |
| Multi-cause (`m=2`, `Q=35.0`) | 8 | `35.00` | `35.00` | `4.3750` | `0.1250` | 11.11% | 88.89% | `0.4861` pts |
| Multi-cause (`m=2`, `Q=35.0`) | 16 | `35.00` | `35.00` | `2.1875` | `0.0625` | 5.88% | 94.12% | `0.1287` pts |

**Exact interpretation:**
- **Strict budget invariance**: Across every `(m, M)`, total bounty emitted equals `70.0 / m` down to exact integer hundredths, unclaimed causes refund cleanly (`35.00` pts for `m=2`, zero cross-cause leakage), and a solo Sybil swarm gains **zero** extra payout while per-Sybil ROI decays strictly as `1/M`.
- **Honest disclosure of simultaneous tie-split dilution**: If 1 honest challenger and `M` Sybils all submit valid reports for the same cause in slot 0 of the same sealed round, equal `divmod` splitting lets the Sybil coalition capture `M/(M+1)` of `Q` while diluting the honest miner to `1/(M+1)`. Marginal gain per added Sybil falls rapidly as `Q / (M(M+1))` (`O(1/M^2)`), so any positive Bittensor UID registration burn / stake cost `c` strictly caps equilibrium Sybil count at `M*` where `c >= Q / (M*(M*+1))`.

### 3.4 Spam Exhaustion & Slashing / Reputation-Decay Governance Sensitivity

In current code (`tasks.LIMIT = 3`, zero slashing):
- Submitting 3 false reports burns all 3 slots for `0.00` pts (`refund = 70.00` pts).
- Burning slot 0 on a false report and placing a valid finding in slot 1 loses the race to an honest slot-0 submission (`0.00` vs. `70.00` pts).
- Attempting a 4th report triggers `Invalid opening` (`0.00` pts) in `market.validate_round` and `ValueError` in `bounty/ledger/service.py`.
- Validator spam work is strictly bounded at `2 * 3 = 6` extra `reference()` calls on `v1` and `0` on `v2`.

However, because **current code applies `bond = 0%` and `gamma = 1.0`**, an uncontested noisy miner who submits 2 false guesses + 1 valid case still earns the full `70.00` pts. The parametric tables below contrast **current code (`*`)** with **recommended mainnet/dTAO governance policies** (not enforced in current code):

**Slashing Bond Sensitivity (`Q = 70.0` pts per root cause):**

| Policy | Bond (% of `Q`) | Bond / False Report | Pure Spammer (`3F, 0V`) Net | Noisy Uncontested (`2F, 1V`) Net | Single-Guess Breakeven Precision `b/(Q+b)` |
|---|---:|---:|---:|---:|---:|
| **Current code (`*`)** | `0.0%` | `0.00` pts | `0.00` pts | `70.00` pts | `0.00%` |
| Recommended (light) | `5.0%` | `3.50` pts | `-10.50` pts | `63.00` pts | `4.76%` |
| Recommended (medium) | `10.0%` | `7.00` pts | `-21.00` pts | `56.00` pts | `9.09%` |
| Recommended (strict) | `25.0%` | `17.50` pts | `-52.50` pts | `35.00` pts | `20.00%` |

**Exponential Reputation-Decay Multiplier (`gamma^f` over Cumulative Faults `f`):**

| Policy | `gamma` | `f = 1` | `f = 2` | `f = 3` | `f = 5` | `f = 10` |
|---|---:|---:|---:|---:|---:|---:|
| **Current code (`*`)** | `1.00` | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| Gentle decay | `0.90` | 90.00% | 81.00% | 72.90% | 59.05% | 34.87% |
| Moderate decay | `0.75` | 75.00% | 56.25% | 42.19% | 23.73% | 5.63% |
| Aggressive decay | `0.50` | 50.00% | 25.00% | 12.50% | 3.12% | 0.10% |

---

## 4. Scalability, Liveness & dTAO Economic Sustainability

### 4.1 Verification Complexity `O(k + |D|)` vs. Auditor `O(N)` & Wire Limit

Each auditor performs a full `O(N)` pass (`2N` total evaluations per version), while the validator evaluates only `disputed | challenged | samples` (`O(k + |D|)` on `v1`, strictly `O(k) = 64` on clean `v2`). Using the exact canonical JSON audit-envelope overhead measured on real `vsr-math500` responses (`333` bytes fixed overhead + `N`-byte ASCII label bitstring + serialized `changes` indices) against `transport.LIMIT_BYTES = 131,072` bytes (128 KiB):

| Benchmark `N` | Dual Auditor Evals (`2N`) | Validator `v2` Clean (`k`) | Validator `v1` Sparse (`d=10`) | Validator `v1` (`1.47%` MATH density) | Compression (`2N / v2`) | Est. Audit Payload (`1.47%`) | Fits `128 KiB` Cap? |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 200 | 64 | 80 | 71 | **3.1x** | 436 B | Yes |
| 1,000 | 2,000 | 64 | 80 | 85 | **31.2x** | 1,393 B | Yes |
| **5,709** (`vsr-math500`) | 11,418 | 64 | 80 | 154 | **178.4x** | 6,462 B | Yes |
| 50,000 | 100,000 | 64 | 80 | 806 | **1,562.5x** | 54,749 B | Yes |
| 100,000 | 200,000 | 64 | 80 | 1,541 | **3,125.0x** | 109,159 B | Yes |

**Explicit scaling ceilings:**
- **Systemic defects (`|D| = Theta(N)`)**: When a defect impacts a constant fraction of rows, `v1` validator recomputation grows linearly in `|D|` (`1,541` checks at `N = 100,000` and `1.47%` defect rate, still a `129.8x` reduction vs. dual auditors), while repaired `v2` remains constant at `64` checks (`3,125.0x` reduction).
- **Wire payload ceiling (`transport.LIMIT_BYTES = 131,072` bytes)**: Raw ASCII `"0"/"1"` bitstrings hit the 128 KiB HTTP body limit at **`N = 130,739` rows** for clean `v2` responses (and ~118k rows at 1.47% defect density). Scaling beyond 130k rows requires bit-packing (8x capacity -> ~1M rows) or Merkle-root label commitments with on-demand inclusion proofs for `disputed | challenged | samples`.

### 4.2 Multi-Order Throughput & Weight Pooling Anti-Gaming

Pooling integer miner points across orders via `exchange.contributions()` before normalizing prevents small orders from hijacking epoch weight mass:
- On the archived NetUID 8 window (`100.0` pt launch + `1.5` pt `v2` renewal), **pooled weights** assign `34.4828%` to each challenger and `15.5172%` to each auditor. A naive per-order average would inflate each auditor to `32.50%` (**2.09x inflation** from a 1.5-point job!).
- Scaling a 50/50 launch/renewal batch across `K` orders at `vsr-math500` scale:

| Orders `K` | Launches / Renewals | Signed Exchanges | Pooled Miner Points | Pooled Challenger / Auditor Wt | Validator Evals (Upper) | Auditor Evals (Total) | Validator Work Reduction |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 / 0 | 8 | `100.0` | 35.00% / 15.00% | 218 | 22,836 | **104.75x** |
| 10 | 5 / 5 | 70 | `507.5` | 34.48% / 15.52% | 1,410 | 171,270 | **121.47x** |
| 50 | 25 / 25 | 350 | `2,537.5` | 34.48% / 15.52% | 7,050 | 856,350 | **121.47x** |
| 100 | 50 / 50 | 700 | `5,075.0` | 34.48% / 15.52% | 14,100 | 1,712,700 | **121.47x** |

### 4.3 Liveness / Freeze Safety & Affine-Style UID-0 Unearned Weight Burn

Protocol-level fault injection against `market.validate_round` and `market.settle` on `retrieval-at-2`:

| Fault Scenario | Frozen? | Paid Points | Refund Points | Certificate | Proposed Miner Weights |
|---|---:|---:|---:|---:|---|
| `auditor_disagreement` (2-version) | **Yes** | `0.00` | `100.00` | No | `{}` |
| `auditor_disagreement_v1_single` | **Yes** | `0.00` | `100.00` | No | `{}` |
| `auditor_3_dropout` | **Yes** | `0.00` | `100.00` | No | `{}` |
| `auditor_4_dropout` | **Yes** | `0.00` | `100.00` | No | `{}` |
| `challenger_1_dropout` | No | `100.00` | `0.00` | Yes | `{"2": 0.70, "3": 0.15, "4": 0.15}` |
| `both_challengers_dropout` | No | `30.00` | `70.00` | Yes | `{"3": 0.50, "4": 0.50}` |

**Game-theoretic finding — Why Affine-style UID-0 Unearned Weight Burn matters for dTAO:**
In the current prototype (`subnet/market.py`), refunds are excluded from `proposed_weights`. When both challengers drop out or are censored (`paid = 30.0`, `refund = 70.0`), the two auditors' relative weight jumps from `15.0%` each to `50.0%` each (**3.33x amplification**). And on a frozen round, skipping `set_weights` can leave stale prior-epoch weights collecting emissions on-chain. Comparing current code against an **Affine-style UID-0 burn policy** (explicitly a recommended mainnet/dTAO upgrade, not enforced in current `subnet/market.py`):

| Protocol State | Paid / Budget (pts) | Current Code Auditor Wt | UID-0 Burn (Frozen-Only) | UID-0 Burn (Budget-Proportional) | Auditor Inflation Without Prop. Burn |
|---|---:|---:|---:|---:|---:|
| `full_two_version_order` | `100.0 / 100.0` | `15.00%` | `0.00%` burn (`15.0%` aud) | `0.00%` burn (`15.0%` aud) | `1.00x` |
| `both_challengers_absent_or_censored` | `30.0 / 100.0` | `50.00%` | `0.00%` burn (`50.0%` aud) | **`70.00%` burn** (`15.0%` aud) | **`3.33x`** |
| `clean_v2_renewal_standalone` | `1.5 / 10.0` | `50.00%` | `0.00%` burn (`50.0%` aud) | **`85.00%` burn** (`7.5%` aud) | **`6.67x`** |
| `frozen_round_disagreement_or_dropout` | `0.0 / 100.0` | `0.00%` (`{}`) | **`100.00%` burn (`{"0": 1.0}`)** | **`100.00%` burn (`{"0": 1.0}`)** | n/a |
| `netuid8_pooled_window` | `101.5 / 110.0` | `15.52%` | `0.00%` burn (`15.52%` aud) | **`7.73%` burn** (`14.32%` aud) | `1.08x` |

Budget-proportional UID-0 burn holds each auditor's epoch weight invariant at `15.0%` even if challengers fail, eliminating any incentive for auditors to grief or censor challengers.

### 4.4 Bounty / Audit Split & Re-Audit Reserve Sustainability

**Parametric Bounty / Audit Split Sensitivity (100-pt Two-Version Order, Denominators Separated):**

| Split (`Bounty/Audit`) | Customer: Auditor / Ver (pts) | Customer: Clean `v2` Refund (pts) | Miner Weight: Solo Winner | Miner Weight: Per Auditor | Winner / Auditor Ratio | Observed Localnet (`50%` Miner Pool) Winner / Aud | Reference dTAO (`41%` Miner Pool, Not Observed) Winner / Aud |
|---|---:|---:|---:|---:|---:|---:|---:|
| `80/20` | `5.00` | `90.00` | `80.00%` | `10.00%` | `8.00x` | `40.00%` / `5.00%` | `32.80%` / `4.10%` |
| **`70/30` (current)** | **`7.50`** | **`85.00`** | **`70.00%`** | **`15.00%`** | **`4.67x`** | **`35.00%` / `7.50%`** | **`28.70%` / `6.15%`** |
| `60/40` | `10.00` | `80.00` | `60.00%` | `20.00%` | `3.00x` | `30.00%` / `10.00%` | `24.60%` / `8.20%` |
| `50/50` | `12.50` | `75.00` | `50.00%` | `25.00%` | `2.00x` | `25.00%` / `12.50%` | `20.50%` / `10.25%` |

At `80/20`, each auditor earns only `5.00` pts per full `O(N)` pass (`8.00x` below a solo challenger), risking auditor under-provision on large benchmarks. At `50/50`, discovery incentives shrink to `2.00x` auditor pay. `70/30` (current default) and `60/40` sit in the balanced band, with `60/40` preferable if full-dataset `O(N)` audit compute costs dominate challenger search costs.

**Usage-Funded Re-Audit Reserve Breakeven (`subnet/exchange.py` Terms):**

A single-version renewal locks `B_review` escrow points, burns `0.15 * B_review` on a clean `v2` confirmation (returning `85%` to the product reserve), or burns up to `0.85 * B_review` if a new defect is caught (`70%` bounty + `15%` audit):

| Eval Fee (pts) | Reserve Rate | Creator / Eval (pts) | Reserve / Eval (pts) | Escrow `B_review` (pts) | Min Buyers | Evals to Unlock First Re-Audit | Steady-State Evals / Clean Re-Audit | Steady-State Evals / Defective Re-Audit |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`10.0` (current)** | **20%** | `8.00` | `2.00` | `10.0` | 5 | **5** | **0.75** | **4.25** |
| `10.0` | 10% | `9.00` | `1.00` | `10.0` | 5 | 10 | 1.50 | 8.50 |
| `10.0` | 5% | `9.50` | `0.50` | `10.0` | 5 | 20 | 3.00 | 17.00 |
| `10.0` | 30% | `7.00` | `3.00` | `10.0` | 5 | 5 | 0.50 | 2.83 |
| `5.0` | 20% | `4.00` | `1.00` | `10.0` | 5 | 10 | 1.50 | 8.50 |
| `20.0` | 20% | `16.00` | `4.00` | `10.0` | 5 | 5 | 0.38 | 2.12 |
| `10.0` | 20% | `8.00` | `2.00` | `50.0` | 5 | 25 | 3.75 | 21.25 |
| `10.0` | 20% | `8.00` | `2.00` | `100.0` | 5 | 50 | 7.50 | 42.50 |

At the current `subnet/exchange.py` defaults (`10.0` pts fee, `20%` reserve, `10.0` pts escrow, `5` min buyers — reconciled verbatim in [`evidence/economy/README.md`](../evidence/economy/README.md)), `5` paid evaluations unlock the first re-audit; because clean renewals return `8.50` of `10.0` pts to the reserve, steady-state net burn is only `0.75` evaluations per clean re-audit (making the 5-distinct-buyer quorum, not reserve depletion, the binding renewal cadence).

---

## 5. Explicit Open Limitations & Next Mitigations

To maintain strict intellectual honesty, we separate what is **proven in code today** from open production gaps and their concrete engineering mitigations:

1. **No Sybil-Proof Human / Economic Identity**: Disjoint SR25519 hotkeys and distinct OS processes prove cryptographic key separation, **not** distinct real-world operators. *Mitigation*: Bittensor UID registration burn + stake-weighted registration, disjoint coldkey/funding-graph checks, and external attestation for buyer quorums.
2. **Simultaneous Slot-0 Tie-Split Dilution (`M/(M+1)`)**: Fixed root-cause caps prevent protocol drain, but `M` Sybils tying 1 honest miner in slot 0 capture `M/(M+1)` of that root's quota. *Mitigation*: Enforce positive per-UID bond/registration cost `c > Q / (M(M+1))` and consider earlier-round VRF/timestamp-tiered tie-breaking with on-chain weight commit–reveal (CRv2).
3. **Full 4-Miner Collusion Gap on Sparse Large Benchmarks**: Under simultaneous collusion of both auditors AND zero honest challengers, `k = 64` catches `61.48%` on `vsr-math500` (`N = 5,709, d = 84`) and `1.12%` on a 1-bit stealth tamper. *Mitigation*: Adaptive `k = min(N, max(64, ceil(300)))` (achieving ~99% at `1.47%` defect rate while checking only 5.3% of `N`) plus seeded canary/honeypot defects.
4. **Zero Slashing & No Reputation Decay in Current Code**: Current 3-slot capping bounds validator work (`<= 6` checks) but does not penalize uncontested noisy guessing (`bond = 0%`, `gamma = 1.0`). *Mitigation*: Introduce a 5–10% dispute bond and `gamma = 0.75–0.90` rolling fault decay once real stake escrow is wired.
5. **No UID-0 Burn & 2-of-2 Liveness Griefing**: Current code omits UID-0 unearned burn (allowing `3.33x` auditor weight amplification if challengers drop out) and freezes on any single offline auditor. *Mitigation*: Enable budget-proportional UID-0 burn on-chain, add timeout-triggered auditor standby rotation, and move from single-validator localnet to multi-validator Yuma3 + CRv2 consensus.
6. **128 KiB Bitstring Payload Ceiling (`N ~ 130,739` rows)**: Transmitting raw ASCII label strings hits `transport.LIMIT_BYTES = 131,072` bytes near 130k rows. *Mitigation*: Bit-pack label vectors (8x headroom) or commit Merkle roots of labels and transmit leaves only for `disputed | challenged | samples`.
7. **Simulated Points & Unmeasured Field Demand**: All customer ledgers use simulated points and demo buyer keys; commercial willingness to pay and real dTAO alpha liquidity remain unmeasured outside this prototype.

---

## Reproduce

```sh
python -m subnet.adversarial
python -m subnet.adversarial --json
python -m pytest -q tests/test_adversarial.py
```

See [`subnet/adversarial.py`](../subnet/adversarial.py) and [`tests/test_adversarial.py`](../tests/test_adversarial.py) for the complete implementation and automated assertions.
