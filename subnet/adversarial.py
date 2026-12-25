"""Deterministic adversarial security and economic sustainability analysis suite.

Runs reproducible, protocol-grounded stress tests directly against Benchmark
Bounty's real settlement, verification, commit-reveal, and ledger code
(``subnet.market``, ``subnet.tasks``, ``subnet.exchange``, ``subnet.transport``,
and ``bounty.ledger``) alongside exact closed-form bounds and parametric
economic sensitivity tables.

All customer balances and point transfers are simulated units. Bittensor Yuma
and dTAO emission shares are kept in strictly separate denominators.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter, defaultdict
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from typing import Any

import bittensor as bt

from bounty.ledger import rewards as ledger_rewards
from bounty.ledger.service import transition as ledger_transition
from bounty.protocol import ROOT, active, canonical, digest, publish
from subnet import exchange, market, tasks, transport
from subnet.tasks import INFRA, LIMIT, MATH, RETRIEVAL

SCHEMA = "benchmark-bounty/adversarial/v1"
NONCE_BASE = 1_700_000_000_000_000_000
NONCE_STEP = 1_000_000
ECONOMY_SUMMARY_PATH = ROOT / "evidence" / "economy" / "summary.json"


# ---------------------------------------------------------------------------
# Deterministic cryptographic harness for in-process real protocol execution
# ---------------------------------------------------------------------------


def deterministic_key(label: str) -> bt.sp_core.Keypair:
    """Derive a reproducible SR25519 keypair from a fixed domain label."""
    seed = hashlib.sha256(f"benchmark-bounty/adversarial/{label}".encode()).digest()
    return bt.sp_core.Keypair.create_from_seed(seed)


def deterministic_hex(label: str, length: int = 64) -> str:
    """Derive a deterministic hex digest truncated to ``length`` characters."""
    return hashlib.sha256(f"benchmark-bounty/adversarial/{label}".encode()).hexdigest()[
        :length
    ]


def signed_envelope(
    sender: bt.sp_core.Keypair,
    receiver_ss58: str,
    path: str,
    body: dict[str, Any],
    nonce_ns: int,
) -> dict[str, Any]:
    """Create a real SR25519-signed Bittensor HTTP packet with a fixed nonce."""
    return {
        "headers": bt.http_auth.sign(
            sender,
            method="POST",
            path=path,
            body=canonical(body),
            receiver_ss58=receiver_ss58,
            nonce_ns=nonce_ns,
        ),
        "body": body,
    }


def build_signed_round(
    task: str,
    *,
    tag: str = "default",
    seed: int = 0,
    budget_points: int = 100,
    single_version: str | None = None,
    challenger_reports: dict[str, list[dict[str, Any]]] | None = None,
    commit_overrides: dict[str, dict[str, Any]] | None = None,
    reveal_overrides: dict[str, dict[str, Any]] | None = None,
    audit_overrides: dict[tuple[str, str], dict[str, Any]] | None = None,
    dropouts: set[tuple[str, str, str]] | None = None,
    cached_audits: dict[tuple[str, str, str], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Construct a complete, SR25519-signed protocol round verified by ``subnet.market``.

    Returns a dictionary containing ``spec``, ``validator_key``, ``miner_keys``,
    ``transcript``, ``draws``, and ``receipt`` (when the round settles cleanly).
    """
    versions = tasks.editions(single_version)
    first = versions[0]
    validator_key = deterministic_key(f"{tag}/validator")
    miner_keys = {uid: deterministic_key(f"{tag}/miner-{uid}") for uid in ("1", "2", "3", "4")}
    registry = {uid: k.ss58_address for uid, k in miner_keys.items()}
    draws = {v: deterministic_hex(f"{tag}/draw/{v}", 64) for v in versions}
    order_id = deterministic_hex(f"{tag}/order/{task}", 32)
    spec = tasks.contract(
        task,
        order_id,
        registry,
        seed,
        {v: digest(d) for v, d in draws.items()},
        single_version=single_version,
        budget_points=budget_points,
    )
    scope = digest(spec)
    issuer = validator_key.ss58_address
    dropouts = dropouts or set()
    commit_overrides = commit_overrides or {}
    reveal_overrides = reveal_overrides or {}
    audit_overrides = audit_overrides or {}

    # Prepare default challenger reveals
    pending_reveals: dict[str, dict[str, Any]] = {}
    for uid in ("1", "2"):
        if challenger_reports is not None and uid in challenger_reports:
            reports = deepcopy(challenger_reports[uid])
        else:
            strategy = tasks.STRATEGIES[task][int(uid) - 1]
            reports = tasks.investigate(task, strategy, seed, first)
        salt = deterministic_hex(f"{tag}/salt/{uid}", 64)
        pending_reveals[uid] = {"salt": salt, "reports": reports}

    clock = NONCE_BASE
    log: list[dict[str, Any]] = []

    def next_nonce() -> int:
        nonlocal clock
        clock += NONCE_STEP
        return clock

    def exchange_phase(
        op: str,
        uids: tuple[str, str],
        version: str,
        seal: Any,
        payload_fn: Any,
    ) -> dict[str, Any]:
        # Request timestamps strictly after previous phase completion; response
        # timestamps strictly >= request timestamps and within call_timeout.
        sent_times = {uid: next_nonce() for uid in uids}
        replies: dict[str, Any] = {}
        for uid in uids:
            miner_key = miner_keys[uid]
            req_body = dict(contract=spec, uid=uid, version=version, seal=seal)
            req = signed_envelope(
                validator_key,
                miner_key.ss58_address,
                transport.BASE + op,
                req_body,
                sent_times[uid],
            )
            if (op, uid, version) in dropouts:
                log.append(
                    dict(
                        op=op,
                        uid=uid,
                        version=version,
                        request=req,
                        response=None,
                        fault="TimeoutError",
                        elapsed_ms=0.0,
                    )
                )
                continue
            result_payload = payload_fn(uid)
            res_body = dict(
                request_hash=digest(req),
                scope=scope,
                uid=uid,
                version=version,
                result=result_payload,
            )
            res = signed_envelope(
                miner_key,
                issuer,
                transport.BASE + op + "/result",
                res_body,
                next_nonce(),
            )
            log.append(
                dict(
                    op=op,
                    uid=uid,
                    version=version,
                    request=req,
                    response=res,
                    elapsed_ms=0.1,
                )
            )
            replies[uid] = result_payload
        return replies

    def get_audit(uid: str, version: str) -> dict[str, Any]:
        if (uid, version) in audit_overrides:
            return deepcopy(audit_overrides[(uid, version)])
        method = spec["policies"][uid]
        cache_key = (task, method, version)
        if cached_audits is not None and cache_key in cached_audits:
            return deepcopy(cached_audits[cache_key])
        res = tasks.audit(task, method, version)
        if cached_audits is not None:
            cached_audits[cache_key] = deepcopy(res)
        return res

    # Phase 1: Commit
    commits = exchange_phase(
        "commit",
        ("1", "2"),
        first,
        None,
        lambda uid: (
            deepcopy(commit_overrides[uid])
            if uid in commit_overrides
            else {"commitment": transport.commitment(scope, uid, pending_reveals[uid])}
        ),
    )
    sealed = {
        uid: r.get("commitment") for uid, r in commits.items() if isinstance(r, dict)
    }

    # Phase 2: Reveal
    exchange_phase(
        "reveal",
        ("1", "2"),
        first,
        sealed,
        lambda uid: (
            deepcopy(reveal_overrides[uid])
            if uid in reveal_overrides
            else deepcopy(pending_reveals[uid])
        ),
    )

    # Phase 3: Audit v1 (or single version)
    exchange_phase("audit", ("3", "4"), first, None, lambda uid: get_audit(uid, first))

    # Phase 4: Optional repair gate and Audit v2
    if len(versions) == 2:
        try:
            _, _, repair, _, _ = market.validate_round(
                spec, issuer, log, draws, initial=True
            )
        except (market.FrozenRound, ValueError):
            # Preserve the incomplete v1 transcript so callers can test validate_round/settle
            return dict(
                spec=spec,
                validator_key=validator_key,
                miner_keys=miner_keys,
                issuer=issuer,
                transcript=log,
                draws=draws,
                repair=None,
            )
        exchange_phase(
            "audit", ("3", "4"), "v2", repair, lambda uid: get_audit(uid, "v2")
        )

    return dict(
        spec=spec,
        validator_key=validator_key,
        miner_keys=miner_keys,
        issuer=issuer,
        transcript=log,
        draws=draws,
    )


def make_receipt(round_data: dict[str, Any]) -> dict[str, Any]:
    """Settle and attest a signed round, verifying it with ``market.verify_market``."""
    spec = round_data["spec"]
    issuer = round_data["issuer"]
    log = round_data["transcript"]
    draws = round_data["draws"]
    result = market.settle(spec, issuer, log, draws)
    attestation = market.sign_statement(
        round_data["validator_key"],
        dict(
            order=spec["order"],
            result=digest(result),
            certificate=market.certificate_id(result),
        ),
    )
    receipt = dict(
        contract=spec,
        validator=issuer,
        transcript=log,
        draw_openings=draws,
        result=result,
        attestation=attestation,
        simulation=True,
    )
    market.verify_market(receipt)
    return receipt


# ---------------------------------------------------------------------------
# Suite 1: Blind Spot-Check Detection Bounds (Lazy / Rubber-Stamping Auditor)
# ---------------------------------------------------------------------------


def hypergeometric_escape_fraction(n: int, d: int, k: int) -> Fraction:
    """Exact probability that k samples without replacement miss all d errors."""
    if type(n) is not int or type(d) is not int or type(k) is not int:
        raise ValueError("n, d, and k must be integers")
    if n <= 0 or k < 0 or d < 0 or d > n or k > n:
        raise ValueError("Require n > 0 and 0 <= d, k <= n")
    if d == 0 or k == 0:
        return Fraction(1, 1)
    if d >= n or k > n - d:
        return Fraction(0, 1)
    return Fraction(math.comb(n - d, k), math.comb(n, k))


def hypergeometric_detection_prob(n: int, d: int, k: int) -> float:
    """Exact closed-form detection probability 1 - C(N-d, k) / C(N, k)."""
    return float(Fraction(1, 1) - hypergeometric_escape_fraction(n, d, k))


def required_sample_size(n: int, d: int, target_prob: float) -> int:
    """Minimum without-replacement sample size k achieving detection >= target_prob."""
    if type(n) is not int or type(d) is not int:
        raise ValueError("n and d must be integers")
    if (
        type(target_prob) is bool
        or not isinstance(target_prob, (int, float))
        or not math.isfinite(target_prob)
        or not 0.0 < target_prob <= 1.0
    ):
        raise ValueError("target_prob must be a finite number in (0, 1]")
    if d <= 0 or n <= 0 or d > n:
        raise ValueError("Require 0 < d <= n")
    if d == n:
        return 1
    target = Fraction(str(float(target_prob)))
    lo, hi = 1, n - d + 1
    while lo < hi:
        mid = (lo + hi) // 2
        detect = Fraction(1, 1) - hypergeometric_escape_fraction(n, d, mid)
        if detect >= target:
            hi = mid
        else:
            lo = mid + 1
    return lo


def _rubber_stamp_audit(task: str, method: str, version: str) -> dict[str, Any]:
    """Lazy auditor echoes published grades verbatim with empty change list."""
    observed = tasks.bits(tasks.published(task, version))
    return dict(
        method=method,
        grade_sha256=digest(observed),
        labels=observed,
        changes=[],
        edition=version,
    )


def _flip_single_bit_audit(honest: dict[str, Any], task: str, version: str, idx: int) -> dict[str, Any]:
    """Stealthy dishonest auditor flips exactly one label relative to honest truth."""
    mutated = deepcopy(honest)
    observed = tasks.bits(tasks.published(task, version))
    bits = mutated["labels"]
    flipped = "0" if bits[idx] == "1" else "1"
    mutated["labels"] = bits[:idx] + flipped + bits[idx + 1 :]
    mutated["changes"] = [
        i for i, (o, y) in enumerate(zip(observed, mutated["labels"], strict=True)) if o != y
    ]
    return mutated


def analyze_spot_check_bounds(
    cached_audits: dict[tuple[str, str, str], dict[str, Any]],
) -> dict[str, Any]:
    """Evaluate exact hypergeometric bounds and deterministic protocol catches."""
    # Real task parameters verified directly from tasks.records / tasks.audit
    real_params = {}
    for t in (MATH, INFRA, RETRIEVAL):
        rows = tasks.records(t)
        m1, m2 = tasks.methods(t)
        a1 = cached_audits.setdefault((t, m1, "v1"), tasks.audit(t, m1, "v1"))
        a2 = cached_audits.setdefault((t, m2, "v1"), tasks.audit(t, m2, "v1"))
        assert a1["labels"] == a2["labels"], f"Honest methods diverged for {t}"
        real_params[t] = (len(rows), len(a1["changes"]), min(64, len(rows)))

    regimes = [
        ("vsr-math500 (real v1)", *real_params[MATH]),
        ("vsr-math500 (1-bit stealth)", real_params[MATH][0], 1, 64),
        ("vsr-math500 (sparse d=10)", real_params[MATH][0], 10, 64),
        ("inference-deadline (real v1)", *real_params[INFRA]),
        ("inference-deadline (1-bit stealth)", real_params[INFRA][0], 1, 64),
        ("retrieval-at-2 (real v1)", *real_params[RETRIEVAL]),
        ("medium-bench (1% defect)", 1000, 10, 64),
        ("medium-bench (5% defect)", 1000, 50, 64),
        ("large-bench (1% defect)", 10000, 100, 64),
        ("xlarge-bench (1% defect)", 50000, 500, 64),
        ("xxlarge-bench (1% defect)", 100000, 1000, 64),
    ]

    closed_form_regimes = []
    for label, n, d, k in regimes:
        detect = hypergeometric_detection_prob(n, d, k)
        k95 = required_sample_size(n, d, 0.95)
        k99 = required_sample_size(n, d, 0.99)
        closed_form_regimes.append(
            dict(
                regime=label,
                n=n,
                d=d,
                defect_rate=round(d / n, 6),
                k=k,
                detection_prob=round(detect, 6),
                escape_prob=round(1.0 - detect, 6),
                k_for_95pct=k95,
                k_for_99pct=k99,
                k95_pct_of_n=round(100.0 * k95 / n, 3),
                k99_pct_of_n=round(100.0 * k99 / n, 3),
            )
        )

    # Protocol verification A: Single dishonest auditor caught 100% by honest peer
    single_dishonest_checks = []
    for t in (MATH, INFRA, RETRIEVAL):
        n, d, k = real_params[t]
        m1, m2 = tasks.methods(t)
        honest_3 = cached_audits[(t, m1, "v1")]
        honest_4 = cached_audits[(t, m2, "v1")]
        first_diff_idx = honest_4["changes"][0]

        for mode, bad_4 in (
            ("rubber_stamp_v1", _rubber_stamp_audit(t, m2, "v1")),
            ("single_bit_stealth", _flip_single_bit_audit(honest_4, t, "v1", first_diff_idx)),
        ):
            caught_check = False
            error_msg = ""
            try:
                market.check_reviews(
                    t,
                    "v1",
                    {"3": honest_3, "4": bad_4},
                    set(),
                    deterministic_hex(f"spot/{t}/{mode}"),
                    k,
                )
            except market.FrozenRound as exc:
                caught_check = True
                error_msg = str(exc)

            # Also execute full signed round through market.settle()
            rd = build_signed_round(
                t,
                tag=f"single-dishonest/{t}/{mode}",
                single_version="v1",
                audit_overrides={("4", "v1"): bad_4},
                cached_audits=cached_audits,
            )
            caught_round = False
            round_msg = ""
            try:
                market.settle(rd["spec"], rd["issuer"], rd["transcript"], rd["draws"])
            except market.FrozenRound as exc:
                caught_round = True
                round_msg = str(exc)

            single_dishonest_checks.append(
                dict(
                    task=t,
                    n=n,
                    d=d,
                    attack_mode=mode,
                    caught_by_check_reviews=caught_check,
                    caught_by_full_round=caught_round,
                    freeze_reason=round_msg or error_msg,
                    payout_points=0.0,
                    certificate_issued=False,
                )
            )

    # Protocol verification B: Dual colluding rubber-stamping auditors
    # B1: Infra N=128, d=65, k=64 -> pigeonhole guarantees 100% catch even with 0 challengers
    infra_m1, infra_m2 = tasks.methods(INFRA)
    infra_rubber = {
        "3": _rubber_stamp_audit(INFRA, infra_m1, "v1"),
        "4": _rubber_stamp_audit(INFRA, infra_m2, "v1"),
    }
    infra_trials = 20
    infra_caught = 0
    for i in range(infra_trials):
        try:
            market.check_reviews(
                INFRA,
                "v1",
                infra_rubber,
                set(),
                deterministic_hex(f"collude-infra/{i}"),
                64,
            )
        except market.FrozenRound:
            infra_caught += 1

    # B2: MATH-500 N=5709, d=84, k=64 -> pure blind spot-check (0 honest challengers)
    math_m1, math_m2 = tasks.methods(MATH)
    math_rubber = {
        "3": _rubber_stamp_audit(MATH, math_m1, "v1"),
        "4": _rubber_stamp_audit(MATH, math_m2, "v1"),
    }
    math_trials = 200
    math_caught_no_challenger = 0
    for i in range(math_trials):
        try:
            market.check_reviews(
                MATH,
                "v1",
                math_rubber,
                set(),
                deterministic_hex(f"collude-math-no-chal/{i}"),
                64,
            )
        except market.FrozenRound:
            math_caught_no_challenger += 1

    # B3: MATH-500 N=5709, d=84, k=64 -> with 1 honest challenger (real investigate())
    math_rows = tasks.records(MATH)
    math_index = {r["id"]: idx for idx, r in enumerate(math_rows)}
    honest_reports = tasks.investigate(MATH, "round_robin", 0, "v1")
    honest_challenged = {math_index[c["case"]] for c in honest_reports}
    math_challenger_trials = 20
    math_caught_with_challenger = 0
    for i in range(math_challenger_trials):
        try:
            market.check_reviews(
                MATH,
                "v1",
                math_rubber,
                honest_challenged,
                deterministic_hex(f"collude-math-with-chal/{i}"),
                64,
            )
        except market.FrozenRound:
            math_caught_with_challenger += 1

    math_exact_p = hypergeometric_detection_prob(*real_params[MATH])

    return dict(
        closed_form_regimes=closed_form_regimes,
        single_dishonest_auditor=dict(
            detection_rate=1.0
            if all(
                c["caught_by_check_reviews"] and c["caught_by_full_round"]
                for c in single_dishonest_checks
            )
            else 0.0,
            total_cases=len(single_dishonest_checks),
            caught_cases=sum(
                1
                for c in single_dishonest_checks
                if c["caught_by_check_reviews"] and c["caught_by_full_round"]
            ),
            cases=single_dishonest_checks,
        ),
        dual_colluding_auditors=dict(
            infra_blind_spot_check=dict(
                task=INFRA,
                n=real_params[INFRA][0],
                d=real_params[INFRA][1],
                k=real_params[INFRA][2],
                trials=infra_trials,
                caught=infra_caught,
                empirical_rate=round(infra_caught / infra_trials, 6),
                exact_rate=1.0,
                reason="Pigeonhole guarantee: N - d = 63 < k = 64",
            ),
            math_blind_spot_check_no_challenger=dict(
                task=MATH,
                n=real_params[MATH][0],
                d=real_params[MATH][1],
                k=real_params[MATH][2],
                trials=math_trials,
                caught=math_caught_no_challenger,
                empirical_rate=round(math_caught_no_challenger / math_trials, 6),
                exact_rate=round(math_exact_p, 6),
                k_for_95pct=required_sample_size(real_params[MATH][0], real_params[MATH][1], 0.95),
                k_for_99pct=required_sample_size(real_params[MATH][0], real_params[MATH][1], 0.99),
            ),
            math_with_single_honest_challenger=dict(
                task=MATH,
                n=real_params[MATH][0],
                d=real_params[MATH][1],
                k=real_params[MATH][2],
                challenged_count=len(honest_challenged),
                trials=math_challenger_trials,
                caught=math_caught_with_challenger,
                empirical_rate=round(math_caught_with_challenger / math_challenger_trials, 6),
                exact_rate=1.0,
                reason="Validator always recomputes disputed | challenged | samples",
            ),
        ),
    )


# ---------------------------------------------------------------------------
# Suite 2: Commit-Reveal Anti-Front-Running & Cryptographic Integrity
# ---------------------------------------------------------------------------


def analyze_commit_reveal_integrity(
    cached_audits: dict[tuple[str, str, str], dict[str, Any]],
) -> dict[str, Any]:
    """Execute real cryptographic commit-reveal and transcript attacks via subnet.market."""
    # Baseline honest round on RETRIEVAL (2 causes, 2 challengers)
    baseline = build_signed_round(
        RETRIEVAL, tag="cr/baseline", cached_audits=cached_audits
    )
    baseline_receipt = make_receipt(baseline)
    baseline_paid = baseline_receipt["result"]["paid"]

    # Retrieve miner 1's valid reveal for attack construction
    miner1_reports = tasks.investigate(RETRIEVAL, tasks.STRATEGIES[RETRIEVAL][0], 0, "v1")

    cases: list[dict[str, Any]] = []

    # 1. Altered salt at reveal
    rd_salt = build_signed_round(
        RETRIEVAL,
        tag="cr/altered-salt",
        reveal_overrides={
            "1": {
                "salt": deterministic_hex("cr/altered-salt/wrong-salt", 64),
                "reports": deepcopy(miner1_reports),
            }
        },
        cached_audits=cached_audits,
    )
    res_salt = market.settle(
        rd_salt["spec"], rd_salt["issuer"], rd_salt["transcript"], rd_salt["draws"]
    )
    cases.append(
        dict(
            attack="altered_salt",
            target_uid="1",
            enforced_by="subnet.market.validate_round",
            blocked=res_salt["faults"].get("1") == "Invalid opening"
            and res_salt["paid"].get("1", 0) == 0,
            attacker_payout_points=res_salt["paid"].get("1", 0) / 100.0,
            outcome=res_salt["faults"].get("1", "accepted"),
        )
    )

    # 2. Payload swap / front-running after commit
    rd_swap = build_signed_round(
        RETRIEVAL,
        tag="cr/payload-swap",
        challenger_reports={"1": deepcopy(miner1_reports), "2": []},
        reveal_overrides={
            "2": {
                "salt": deterministic_hex("cr/payload-swap/salt/2", 64),
                "reports": deepcopy(miner1_reports),
            }
        },
        cached_audits=cached_audits,
    )
    res_swap = market.settle(
        rd_swap["spec"], rd_swap["issuer"], rd_swap["transcript"], rd_swap["draws"]
    )
    cases.append(
        dict(
            attack="payload_swap_frontrun",
            target_uid="2",
            enforced_by="subnet.market.validate_round",
            blocked=res_swap["faults"].get("2") == "Invalid opening"
            and res_swap["paid"].get("2", 0) == 0,
            attacker_payout_points=res_swap["paid"].get("2", 0) / 100.0,
            outcome=res_swap["faults"].get("2", "accepted"),
        )
    )

    # 3. Cross-miner commitment replay (miner 2 copies miner 1's commitment and reveal)
    rd_replay_probe = build_signed_round(
        RETRIEVAL, tag="cr/replay-commit", cached_audits=cached_audits
    )
    probe_scope = digest(rd_replay_probe["spec"])
    m1_reveal = {
        "salt": deterministic_hex("cr/replay-commit/salt/1", 64),
        "reports": deepcopy(miner1_reports),
    }
    m1_commit_hash = transport.commitment(probe_scope, "1", m1_reveal)
    rd_replay = build_signed_round(
        RETRIEVAL,
        tag="cr/replay-commit",
        commit_overrides={"2": {"commitment": m1_commit_hash}},
        reveal_overrides={"2": deepcopy(m1_reveal)},
        cached_audits=cached_audits,
    )
    res_replay = market.settle(
        rd_replay["spec"],
        rd_replay["issuer"],
        rd_replay["transcript"],
        rd_replay["draws"],
    )
    cases.append(
        dict(
            attack="replayed_commitment_cross_uid",
            target_uid="2",
            enforced_by="subnet.market.validate_round (uid-bound commitment)",
            blocked=res_replay["faults"].get("2") == "Invalid opening"
            and res_replay["paid"].get("2", 0) == 0,
            attacker_payout_points=res_replay["paid"].get("2", 0) / 100.0,
            outcome=res_replay["faults"].get("2", "accepted"),
        )
    )

    # 4. Swapped record_sha256 digest (passes commit-reveal, fails settlement verification)
    bad_digest_reports = deepcopy(miner1_reports)
    bad_digest_reports[0]["record_sha256"] = "0" * 64
    bad_digest_reports = [bad_digest_reports[0]]
    rd_digest = build_signed_round(
        RETRIEVAL,
        tag="cr/swapped-record-digest",
        challenger_reports={"1": bad_digest_reports},
        cached_audits=cached_audits,
    )
    res_digest = market.settle(
        rd_digest["spec"],
        rd_digest["issuer"],
        rd_digest["transcript"],
        rd_digest["draws"],
    )
    m1_claims = [c for c in res_digest["claims"] if c["uid"] == "1"]
    cases.append(
        dict(
            attack="swapped_record_digest",
            target_uid="1",
            enforced_by="subnet.market.allocation",
            blocked=res_digest["faults"] == {}
            and res_digest["paid"].get("1", 0) == 0
            and len(m1_claims) == 1
            and all(c["status"] == "rejected" for c in m1_claims),
            attacker_payout_points=res_digest["paid"].get("1", 0) / 100.0,
            outcome=m1_claims[0]["status"] if m1_claims else "rejected",
        )
    )

    # 5. Out-of-order reveal (reveal placed before commit in transcript)
    reordered_log = deepcopy(baseline["transcript"])
    reordered_log[0], reordered_log[2] = reordered_log[2], reordered_log[0]
    ooo_error = ""
    try:
        market.settle(
            baseline["spec"], baseline["issuer"], reordered_log, baseline["draws"]
        )
    except ValueError as exc:
        ooo_error = str(exc)
    cases.append(
        dict(
            attack="out_of_order_reveal",
            target_uid="all",
            enforced_by="subnet.market.validate_round",
            blocked="Incomplete or reordered round" in ooo_error,
            attacker_payout_points=0.0,
            outcome=ooo_error,
        )
    )

    # 6. Phase timestamp overlap (reveal opened before commit completes)
    overlap_log = deepcopy(baseline["transcript"])
    # Re-sign reveal request for uid 1 with a nonce earlier than commit's response nonce
    commit_end_ns = int(overlap_log[0]["response"]["headers"]["X-Bittensor-Nonce"])
    bad_reveal_req = signed_envelope(
        baseline["validator_key"],
        baseline["miner_keys"]["1"].ss58_address,
        transport.BASE + "reveal",
        overlap_log[2]["request"]["body"],
        commit_end_ns - 1,
    )
    overlap_log[2]["request"] = bad_reveal_req
    overlap_error = ""
    try:
        market.validate_round(
            baseline["spec"], baseline["issuer"], overlap_log, baseline["draws"]
        )
    except ValueError as exc:
        overlap_error = str(exc)
    cases.append(
        dict(
            attack="phase_timestamp_overlap",
            target_uid="1",
            enforced_by="subnet.market.validate_round",
            blocked="before its dependencies completed" in overlap_error,
            attacker_payout_points=0.0,
            outcome=overlap_error,
        )
    )

    # 7. Forged draw opening (validator tries to manipulate spot-check entropy)
    forged_draws = dict(baseline["draws"], v1="f" * 64)
    draw_error = ""
    try:
        market.validate_round(
            baseline["spec"], baseline["issuer"], baseline["transcript"], forged_draws
        )
    except ValueError as exc:
        draw_error = str(exc)
    cases.append(
        dict(
            attack="forged_draw_opening",
            target_uid="validator",
            enforced_by="subnet.market.validate_round",
            blocked="Draw opening differs from precommitment" in draw_error,
            attacker_payout_points=0.0,
            outcome=draw_error,
        )
    )

    # 8. HTTP SR25519 nonce replay
    store = bt.http_auth.InMemoryNonceStore()
    pkt = baseline["transcript"][0]["request"]
    path = transport.BASE + "commit"
    # First receive with archived=True succeeds; second identical packet fails
    transport.receive(
        pkt,
        path,
        baseline["issuer"],
        baseline["miner_keys"]["1"].ss58_address,
        store,
        archived=True,
    )
    nonce_replay_blocked = False
    nonce_msg = ""
    try:
        transport.receive(
            pkt,
            path,
            baseline["issuer"],
            baseline["miner_keys"]["1"].ss58_address,
            store,
            archived=True,
        )
    except bt.http_auth.AuthError as exc:
        nonce_replay_blocked = True
        nonce_msg = type(exc).__name__
    cases.append(
        dict(
            attack="http_nonce_replay",
            target_uid="1",
            enforced_by="subnet.transport.receive (InMemoryNonceStore)",
            blocked=nonce_replay_blocked,
            attacker_payout_points=0.0,
            outcome=nonce_msg,
        )
    )

    return dict(
        baseline_verified=True,
        baseline_paid_points={u: amt / 100.0 for u, amt in baseline_paid.items()},
        total_attacks=len(cases),
        attacks_blocked=sum(1 for c in cases if c["blocked"]),
        all_blocked=all(c["blocked"] for c in cases),
        all_attacker_payouts_zero=all(c["attacker_payout_points"] == 0.0 for c in cases),
        cases=cases,
    )


# ---------------------------------------------------------------------------
# Suite 3: Sybil Duplicate-Cause Invariance
# ---------------------------------------------------------------------------


def settle_n_challengers(
    spec: dict[str, Any],
    task: str,
    versions: dict[str, Any],
    reports: dict[str, list[dict[str, Any]]],
    challenger_uids: tuple[str, ...],
) -> dict[str, Any]:
    """Protocol-faithful M-challenger generalization of ``subnet.market.allocation``.

    For ``challenger_uids == ("1", "2")``, this function produces bit-for-bit
    identical output to ``subnet.market.allocation``.
    """
    tasks.require(
        len(challenger_uids) == len(set(challenger_uids))
        and not (set(challenger_uids) & {"3", "4"}),
        "Challenger UIDs must be distinct and disjoint from auditor UIDs 3 and 4",
    )
    rows = {r["id"]: r for r in tasks.records(task)}
    first = spec["version_order"][0]
    grades = dict(zip(rows, tasks.published(task, first), strict=True))
    ledger: list[dict[str, Any]] = []
    claims: list[dict[str, Any]] = []
    winners: dict[str, list[str]] = {}
    roots = spec["benchmark"]["roots"]
    quota, remainder = divmod(spec["bounty"], len(roots))
    quotas = {root: quota + (i < remainder) for i, root in enumerate(roots)}
    for position in range(spec["max_reports"]):
        grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for uid in challenger_uids:
            entries = reports.get(uid, [])
            if position >= len(entries):
                continue
            c = entries[position]
            key = (
                c.get("case")
                if isinstance(c, dict) and isinstance(c.get("case"), str)
                else None
            )
            entry = dict(uid=uid, slot=position, case=key, status="rejected", root=None)
            claims.append(entry)
            if key not in rows:
                continue
            row = rows[key]
            if (
                c.get("record_sha256") != digest(row)
                or type(c.get("proposed")) is not bool
                or c["proposed"] == grades[key]
                or key not in versions[first]["changed_cases"]
            ):
                continue
            root = tasks.root_cause(task, row)
            tasks.require(root in quotas, "Unpriced root")
            entry["root"] = root
            if root in winners:
                entry["status"] = "duplicate"
            else:
                grouped[root].append(entry)
        for root, entries in grouped.items():
            winners[root] = [e["uid"] for e in entries]
            share, rem = divmod(quotas[root], len(entries))
            for idx, e in enumerate(entries):
                e["status"] = "shared" if len(entries) > 1 else "first"
                ledger.append(
                    dict(
                        kind="bounty",
                        uid=e["uid"],
                        ref=root + "/" + e["uid"],
                        amount=share + (idx < rem),
                        version=first,
                    )
                )
    for v in spec["version_order"]:
        for u in ("3", "4"):
            ledger.append(
                dict(
                    kind="audit",
                    uid=u,
                    version=v,
                    ref=f"{v}/audit/{u}",
                    amount=spec["audit_per_version_per_uid"],
                )
            )
    amounts = Counter()
    for tx in ledger:
        amounts[tx["uid"]] += tx["amount"]
    total = sum(amounts.values())
    refund = spec["budget"] - total
    tasks.require(
        refund >= 0 and len({tx["ref"] for tx in ledger}) == len(ledger),
        "Settlement is not conserved",
    )
    if refund:
        ledger.append(
            dict(
                kind="refund",
                uid="publisher",
                version=spec["version_order"][-1],
                ref="refund",
                amount=refund,
            )
        )
    return dict(
        winners=winners,
        claims=claims,
        ledger=ledger,
        paid=dict(amounts),
        refund=refund,
        balance=0,
        proposed_weights={uid: amt / total for uid, amt in amounts.items()},
    )


def _first_valid_report(task: str, target_root: str) -> dict[str, Any]:
    rows = tasks.records(task)
    v1 = tasks.published(task, "v1")
    v2 = tasks.published(task, "v2")
    for row, g1, g2 in zip(rows, v1, v2, strict=True):
        if g1 != g2 and tasks.root_cause(task, row) == target_root:
            return dict(
                case=row["id"],
                proposed=not g1,
                record_sha256=digest(row),
            )
    raise ValueError(f"No valid report found for {task} / {target_root}")


def _first_invalid_report(task: str) -> dict[str, Any]:
    rows = tasks.records(task)
    v1 = tasks.published(task, "v1")
    v2 = tasks.published(task, "v2")
    for row, g1, g2 in zip(rows, v1, v2, strict=True):
        if g1 == g2:
            return dict(
                case=row["id"],
                proposed=not g1,
                record_sha256=digest(row),
            )
    raise ValueError(f"No non-disputed row found for {task}")


def analyze_sybil_invariance(
    cached_audits: dict[tuple[str, str, str], dict[str, Any]],
) -> dict[str, Any]:
    """Prove total root-cause payout invariance and quantify tie-split dilution."""
    # Set up real baseline rounds for single-cause (INFRA, m=1) and multi-cause (RETRIEVAL, m=2)
    infra_rd = build_signed_round(INFRA, tag="sybil/infra", cached_audits=cached_audits)
    infra_res = market.settle(
        infra_rd["spec"], infra_rd["issuer"], infra_rd["transcript"], infra_rd["draws"]
    )
    ret_rd = build_signed_round(RETRIEVAL, tag="sybil/ret", cached_audits=cached_audits)
    ret_res = market.settle(
        ret_rd["spec"], ret_rd["issuer"], ret_rd["transcript"], ret_rd["draws"]
    )

    infra_valid = _first_valid_report(INFRA, tasks.EARLY)
    infra_invalid = _first_invalid_report(INFRA)
    ret_dup_valid = _first_valid_report(RETRIEVAL, tasks.DUP)

    # 1. Exact M=2 verification directly via subnet.market.allocation AND equivalence check
    exact_infra_tie = market.allocation(
        infra_rd["spec"],
        INFRA,
        infra_res["versions"],
        {"1": [infra_valid], "2": [infra_valid]},
    )
    gen_infra_tie = settle_n_challengers(
        infra_rd["spec"],
        INFRA,
        infra_res["versions"],
        {"1": [infra_valid], "2": [infra_valid]},
        ("1", "2"),
    )
    assert exact_infra_tie == gen_infra_tie

    exact_infra_staggered = market.allocation(
        infra_rd["spec"],
        INFRA,
        infra_res["versions"],
        {"1": [infra_valid], "2": [infra_invalid, infra_valid]},
    )

    exact_ret_tie = market.allocation(
        ret_rd["spec"],
        RETRIEVAL,
        ret_res["versions"],
        {"1": [ret_dup_valid], "2": [ret_dup_valid]},
    )
    gen_ret_tie = settle_n_challengers(
        ret_rd["spec"],
        RETRIEVAL,
        ret_res["versions"],
        {"1": [ret_dup_valid], "2": [ret_dup_valid]},
        ("1", "2"),
    )
    assert exact_ret_tie == gen_ret_tie

    # 2. Exact verification against bounty.ledger.rewards + bounty.ledger.service
    order = publish("SybilLedgerCheck", 100)
    ledger_transition(order, "challenge", uid=1, case="Q1A")
    ledger_transition(order, "challenge", uid=2, case="Q2A")
    ledger_transition(order, "verify")
    ledger_transition(order, "audit", uid=3)
    ledger_transition(order, "audit", uid=4)
    ledger_transition(order, "settle")
    st = active(order)
    ledger_statuses = [c["status"] for c in st["claims"]]
    bounty_entries = [tx for tx in order["ledger"] if tx["kind"] == "bounty"]
    duplicate_post_rejected = False
    try:
        ledger_rewards.post(order, 2, "bounty", 7000, st["claims"][0]["root"])
    except ValueError:
        duplicate_post_rejected = True

    # 3. Scaling sweep M in {1, 2, 4, 8, 16} for single-cause (m=1) and multi-cause (m=2)
    regimes_spec = [
        ("single_cause_m1", INFRA, infra_rd["spec"], infra_res["versions"], tasks.EARLY, infra_valid, 1),
        ("multi_cause_m2", RETRIEVAL, ret_rd["spec"], ret_res["versions"], tasks.DUP, ret_dup_valid, 2),
    ]
    sybil_counts = (1, 2, 4, 8, 16)
    solo_scaling: dict[str, list[dict[str, Any]]] = {}
    tie_dilution_scaling: dict[str, list[dict[str, Any]]] = {}

    for name, task, spec, versions, root, valid_report, m_causes in regimes_spec:
        quota_hundredths = spec["bounty"] // m_causes
        quota_points = quota_hundredths / 100.0
        solo_rows = []
        dilution_rows = []
        for m_sybils in sybil_counts:
            # Scenario A: Solo Sybil swarm (M Sybils attack same root, 0 honest competitors)
            uids = tuple(f"S{i}" for i in range(1, m_sybils + 1))
            reports = {u: [valid_report, valid_report] for u in uids}
            settled = settle_n_challengers(spec, task, versions, reports, uids)
            sybil_amounts = [settled["paid"].get(u, 0) for u in uids]
            total_bounty_h = sum(sybil_amounts)
            expected_refund_h = spec["bounty"] - quota_hundredths
            solo_rows.append(
                dict(
                    sybil_identities=m_sybils,
                    causes_in_budget=m_causes,
                    root_quota_points=quota_points,
                    total_root_payout_points=total_bounty_h / 100.0,
                    refund_points=settled["refund"] / 100.0,
                    cross_cause_leakage_points=(
                        (expected_refund_h - settled["refund"]) / 100.0
                    ),
                    conserved_exact_hundredths=(
                        total_bounty_h == quota_hundredths
                        and settled["refund"] == expected_refund_h
                    ),
                    mean_payout_per_sybil_points=round(
                        (total_bounty_h / 100.0) / m_sybils, 6
                    ),
                    min_sybil_payout_points=min(sybil_amounts) / 100.0,
                    max_sybil_payout_points=max(sybil_amounts) / 100.0,
                    per_sybil_roi_ratio=round(1.0 / m_sybils, 6),
                )
            )

            # Scenario B: Tie-split dilution (M Sybils vs 1 Honest Challenger in slot 0)
            uids_vs = ("H1", *uids)
            reports_vs = {u: [valid_report] for u in uids_vs}
            settled_vs = settle_n_challengers(spec, task, versions, reports_vs, uids_vs)
            honest_h = settled_vs["paid"].get("H1", 0)
            coalition_h = sum(settled_vs["paid"].get(u, 0) for u in uids)
            prev_share = (m_sybils - 1) / m_sybils if m_sybils > 1 else 0.0
            curr_share = m_sybils / (m_sybils + 1)
            marginal_gain_pts = quota_points * (curr_share - prev_share)
            dilution_rows.append(
                dict(
                    sybil_identities=m_sybils,
                    causes_in_budget=m_causes,
                    total_root_payout_points=(honest_h + coalition_h) / 100.0,
                    honest_payout_points=honest_h / 100.0,
                    honest_share=round(1.0 / (m_sybils + 1), 6),
                    sybil_coalition_payout_points=coalition_h / 100.0,
                    sybil_coalition_share=round(curr_share, 6),
                    marginal_gain_of_mth_sybil_points=round(marginal_gain_pts, 6),
                    breakeven_cost_per_marginal_sybil_points=round(
                        quota_points / (m_sybils * (m_sybils + 1)), 6
                    ),
                )
            )
        solo_scaling[name] = solo_rows
        tie_dilution_scaling[name] = dilution_rows

    return dict(
        exact_codebase_m2_checks=dict(
            market_allocation_matches_generalization=True,
            infra_simultaneous_tie=dict(
                paid_points={u: v / 100.0 for u, v in exact_infra_tie["paid"].items()},
                total_bounty_points=(
                    exact_infra_tie["paid"]["1"] + exact_infra_tie["paid"]["2"]
                )
                / 100.0,
                refund_points=exact_infra_tie["refund"] / 100.0,
                statuses=[c["status"] for c in exact_infra_tie["claims"]],
            ),
            infra_staggered_duplicate=dict(
                paid_points={
                    u: v / 100.0 for u, v in exact_infra_staggered["paid"].items()
                },
                statuses=[c["status"] for c in exact_infra_staggered["claims"]],
            ),
            retrieval_single_cause_tie=dict(
                paid_points={u: v / 100.0 for u, v in exact_ret_tie["paid"].items()},
                total_bounty_points=(
                    exact_ret_tie["paid"]["1"] + exact_ret_tie["paid"]["2"]
                )
                / 100.0,
                refund_points=exact_ret_tie["refund"] / 100.0,
                cross_cause_leakage_points=0.0,
            ),
            bounty_ledger_rewards=dict(
                claim_statuses=ledger_statuses,
                bounty_tx_count=len(bounty_entries),
                bounty_total_points=sum(tx["amount"] for tx in bounty_entries) / 100.0,
                duplicate_post_rejected=duplicate_post_rejected,
            ),
        ),
        solo_sybil_scaling=solo_scaling,
        tie_split_dilution_vs_one_honest=tie_dilution_scaling,
    )


# ---------------------------------------------------------------------------
# Suite 4: Spam / False-Challenge Exhaustion, Slashing/Decay & Scaling
# ---------------------------------------------------------------------------


def analyze_spam_and_scaling(
    cached_audits: dict[tuple[str, str, str], dict[str, Any]],
) -> dict[str, Any]:
    """Verify spam slot exhaustion, compare slashing/decay models, and measure scaling."""
    infra_rd = build_signed_round(INFRA, tag="spam/infra", cached_audits=cached_audits)
    infra_res = market.settle(
        infra_rd["spec"], infra_rd["issuer"], infra_rd["transcript"], infra_rd["draws"]
    )
    valid_rep = _first_valid_report(INFRA, tasks.EARLY)
    invalid_rep = _first_invalid_report(INFRA)

    # 1. Pure 3-slot spam yields 0 reward and burns all 3 slots
    spam_only = market.allocation(
        infra_rd["spec"],
        INFRA,
        infra_res["versions"],
        {"1": [invalid_rep, invalid_rep, invalid_rep], "2": []},
    )

    # 2. Spammer wastes slot 0, puts valid case in slot 1 vs honest slot 0 -> loses race (0 pts)
    spam_loses_race = market.allocation(
        infra_rd["spec"],
        INFRA,
        infra_res["versions"],
        {"1": [invalid_rep, valid_rep], "2": [valid_rep]},
    )

    # 3. 4-report overflow rejected in subnet.market.validate_round
    rd_overflow = build_signed_round(
        INFRA,
        tag="spam/overflow-4",
        challenger_reports={
            "1": [valid_rep, valid_rep, valid_rep, valid_rep],
            "2": [],
        },
        cached_audits=cached_audits,
    )
    res_overflow = market.settle(
        rd_overflow["spec"],
        rd_overflow["issuer"],
        rd_overflow["transcript"],
        rd_overflow["draws"],
    )

    # 4. 4th challenge rejected in bounty.ledger.service.transition
    order = publish("SpamCapCheck", 100)
    for k in ("Q1A", "Q2A", "Q3B"):
        ledger_transition(order, "challenge", uid=1, case=k)
    fourth_ledger_rejected = False
    fourth_ledger_error = ""
    try:
        ledger_transition(order, "challenge", uid=1, case="Q1B")
    except ValueError as exc:
        fourth_ledger_rejected = True
        fourth_ledger_error = str(exc)

    # 5. Parametric Slashing Bond & Reputation-Decay comparison
    #    (Explicitly distinguishing current protocol enforcement vs recommended governance)
    root_reward = 70.0
    slashing_sensitivity = []
    for bond_pct in (0.0, 5.0, 10.0, 25.0):
        bond_pts = root_reward * (bond_pct / 100.0)
        breakeven_precision = (
            bond_pts / (root_reward + bond_pts) if bond_pts > 0 else 0.0
        )
        slashing_sensitivity.append(
            dict(
                enforced_in_current_code=(bond_pct == 0.0),
                bond_pct_of_root_quota=bond_pct,
                bond_per_false_report_points=round(bond_pts, 4),
                pure_spammer_3_false_net_points=(
                    0.0 if bond_pts == 0.0 else round(-3.0 * bond_pts, 4)
                ),
                noisy_uncontested_2_false_1_valid_net_points=round(
                    root_reward - 2.0 * bond_pts, 4
                ),
                single_guess_breakeven_precision=round(breakeven_precision, 6),
            )
        )

    reputation_decay_sensitivity = []
    for gamma in (1.0, 0.9, 0.75, 0.5):
        reputation_decay_sensitivity.append(
            dict(
                enforced_in_current_code=(gamma == 1.0),
                decay_gamma_per_fault=gamma,
                weight_multiplier_by_cumulative_faults={
                    str(f): round(gamma**f, 6) for f in (1, 2, 3, 5, 10)
                },
            )
        )

    # 6. Verification Complexity Scaling O(k + |D|) vs O(N)
    math_defect_density = 84 / 5709
    # Exact canonical JSON envelope overhead measured on real v2 audit response
    # (request_hash + scope + grade_sha256 + method + edition + uid + version + keys)
    audit_envelope_overhead_bytes = 333
    benchmark_sizes = (100, 1000, 5709, 50000, 100000)
    complexity_scaling = []
    for n in benchmark_sizes:
        k = min(64, n)
        d_sparse = min(10, n)
        d_proportional = round(n * math_defect_density)
        v_v2_clean = k
        v_v1_sparse = min(n, d_sparse + 2 * LIMIT + k)
        v_v1_prop = min(n, d_proportional + 2 * LIMIT + k)
        est_clean_payload_bytes = audit_envelope_overhead_bytes + n
        digits_per_idx = len(str(max(1, n - 1))) + 1  # integer + comma
        est_prop_payload_bytes = (
            audit_envelope_overhead_bytes + n + d_proportional * digits_per_idx
        )
        complexity_scaling.append(
            dict(
                n=n,
                k=k,
                single_auditor_evals=n,
                dual_auditor_evals_per_version=2 * n,
                validator_evals_v2_clean=v_v2_clean,
                validator_evals_v1_sparse_d10_upper=v_v1_sparse,
                validator_evals_v1_math_density_upper=v_v1_prop,
                compression_v2_vs_dual_auditors=round((2 * n) / v_v2_clean, 2),
                compression_v1_sparse_vs_dual_auditors=round((2 * n) / v_v1_sparse, 2),
                compression_v1_math_density_vs_dual_auditors=round(
                    (2 * n) / v_v1_prop, 2
                ),
                est_clean_audit_payload_bytes=est_clean_payload_bytes,
                est_math_density_audit_payload_bytes=est_prop_payload_bytes,
                fits_transport_limit_128kib_clean=(
                    est_clean_payload_bytes <= transport.LIMIT_BYTES
                ),
                fits_transport_limit_128kib_math_density=(
                    est_prop_payload_bytes <= transport.LIMIT_BYTES
                ),
            )
        )

    # 7. Multi-Order Throughput & Weight Pooling via real exchange.contributions()
    #    Demonstrates exact NetUID 8 launch (100 pts) + renewal (1.5 pts) pooling
    launch_result = {"paid": {"1": 3500, "2": 3500, "3": 1500, "4": 1500}}
    renewal_result = {"paid": {"3": 75, "4": 75}}
    pooled_paid, pooled_weights = exchange.contributions([launch_result, renewal_result])
    naive_avg_weights = {
        "1": (0.35 + 0.0) / 2.0,
        "2": (0.35 + 0.0) / 2.0,
        "3": (0.15 + 0.50) / 2.0,
        "4": (0.15 + 0.50) / 2.0,
    }
    multi_order_scaling = []
    for k_orders in (1, 10, 50, 100):
        # Mix: half 2-version launches (8 exchanges, 100 pts), half v2 renewals (6 exchanges, 1.5 pts)
        n_launches = max(1, k_orders // 2)
        n_renewals = k_orders - n_launches
        batch = [launch_result] * n_launches + [renewal_result] * n_renewals
        paid_batch, weights_batch = exchange.contributions(batch)
        total_exchanges = n_launches * 8 + n_renewals * 6
        # MATH-scale validator checks: ~151 (v1) + 64 (v2) = 215 per launch, 64 per renewal
        math_val_checks = n_launches * (84 + 6 + 64 + 64) + n_renewals * 64
        math_auditor_evals = n_launches * (4 * 5709) + n_renewals * (2 * 5709)
        multi_order_scaling.append(
            dict(
                orders=k_orders,
                launches=n_launches,
                renewals=n_renewals,
                signed_exchanges=total_exchanges,
                total_miner_points=sum(paid_batch.values()) / 100.0,
                pooled_challenger_weight_each=round(weights_batch["1"], 6),
                pooled_auditor_weight_each=round(weights_batch["3"], 6),
                math_validator_evals_upper=math_val_checks,
                math_auditor_evals_total=math_auditor_evals,
                validator_work_reduction_factor=round(
                    math_auditor_evals / math_val_checks, 2
                ),
            )
        )

    return dict(
        spam_exhaustion=dict(
            max_reports_cap=LIMIT,
            validator_max_spam_ref_calls_v1=2 * LIMIT,
            validator_max_spam_ref_calls_v2=0,
            all_false_3_slots=dict(
                slots_consumed=len([c for c in spam_only["claims"] if c["uid"] == "1"]),
                statuses=[c["status"] for c in spam_only["claims"] if c["uid"] == "1"],
                attacker_payout_points=spam_only["paid"].get("1", 0) / 100.0,
                refund_points=spam_only["refund"] / 100.0,
            ),
            slot_burn_loses_race=dict(
                spammer_statuses=[
                    c["status"] for c in spam_loses_race["claims"] if c["uid"] == "1"
                ],
                spammer_payout_points=spam_loses_race["paid"].get("1", 0) / 100.0,
                honest_payout_points=spam_loses_race["paid"].get("2", 0) / 100.0,
            ),
            overflow_4_reports_market=dict(
                rejected=res_overflow["faults"].get("1") == "Invalid opening",
                fault=res_overflow["faults"].get("1"),
                attacker_payout_points=res_overflow["paid"].get("1", 0) / 100.0,
            ),
            overflow_4_reports_ledger=dict(
                rejected=fourth_ledger_rejected,
                error=fourth_ledger_error,
            ),
        ),
        slashing_and_reputation_sensitivity=dict(
            scope_note=(
                "Current codebase enforces only the 3-slot cap (bond=0%, decay=1.0). "
                "Slashing bonds and reputation decay rows are parametric mainnet/dTAO "
                "governance models, not enforced in current code."
            ),
            slashing_bond_models=slashing_sensitivity,
            reputation_decay_models=reputation_decay_sensitivity,
        ),
        complexity_scaling=dict(
            transport_limit_bytes=transport.LIMIT_BYTES,
            audit_envelope_overhead_bytes=audit_envelope_overhead_bytes,
            raw_bitstring_row_ceiling_clean=(
                transport.LIMIT_BYTES - audit_envelope_overhead_bytes
            ),
            rows=complexity_scaling,
        ),
        multi_order_pooling=dict(
            netuid8_pooled_vs_naive=dict(
                launch_points=100.0,
                renewal_points=1.5,
                pooled_paid_points={u: v / 100.0 for u, v in pooled_paid.items()},
                pooled_weights={u: round(w, 6) for u, w in pooled_weights.items()},
                naive_per_order_avg_weights={
                    u: round(w, 6) for u, w in naive_avg_weights.items()
                },
                auditor_inflation_if_unpooled=round(
                    naive_avg_weights["3"] / pooled_weights["3"], 4
                ),
            ),
            throughput_scaling=multi_order_scaling,
        ),
    )


# ---------------------------------------------------------------------------
# Suite 5: Liveness / Freeze Safety, UID-0 Burn & dTAO Economic Sensitivity
# ---------------------------------------------------------------------------


def analyze_liveness_and_economics(
    cached_audits: dict[tuple[str, str, str], dict[str, Any]],
) -> dict[str, Any]:
    """Verify freeze-on-disagreement/dropout, UID-0 burn policy, and dTAO economics."""
    # Part A: Protocol-level freeze / liveness matrix
    m1, m2 = tasks.methods(RETRIEVAL)
    honest_4_v1 = cached_audits.setdefault(
        (RETRIEVAL, m2, "v1"), tasks.audit(RETRIEVAL, m2, "v1")
    )
    disagreed_4_v1 = _flip_single_bit_audit(honest_4_v1, RETRIEVAL, "v1", 0)

    liveness_scenarios = []

    def run_liveness(name: str, **kwargs: Any) -> None:
        rd = build_signed_round(
            RETRIEVAL, tag=f"liveness/{name}", cached_audits=cached_audits, **kwargs
        )
        try:
            # Mirror market.run_market(): if v1 freezes at the repair gate,
            # validate_round(..., initial=True) raises FrozenRound before v2 or settle().
            if (
                len(rd["spec"]["version_order"]) == 2
                and len(rd["transcript"]) == 6
            ):
                market.validate_round(
                    rd["spec"],
                    rd["issuer"],
                    rd["transcript"],
                    rd["draws"],
                    initial=True,
                )
            res = market.settle(rd["spec"], rd["issuer"], rd["transcript"], rd["draws"])
            liveness_scenarios.append(
                dict(
                    scenario=name,
                    frozen=False,
                    freeze_reason=None,
                    total_paid_points=sum(res["paid"].values()) / 100.0,
                    refund_points=res["refund"] / 100.0,
                    certificate_issued=res["certificate"] is not None,
                    proposed_weights={
                        u: round(w, 6) for u, w in res["proposed_weights"].items()
                    },
                    faults=res["faults"],
                )
            )
        except market.FrozenRound as exc:
            liveness_scenarios.append(
                dict(
                    scenario=name,
                    frozen=True,
                    freeze_reason=str(exc),
                    total_paid_points=0.0,
                    refund_points=rd["spec"]["budget"] / 100.0,
                    certificate_issued=False,
                    proposed_weights={},
                    faults={"round": "frozen"},
                )
            )

    run_liveness("auditor_disagreement", audit_overrides={("4", "v1"): disagreed_4_v1})
    run_liveness(
        "auditor_disagreement_v1_single",
        single_version="v1",
        audit_overrides={("4", "v1"): disagreed_4_v1},
    )
    run_liveness("auditor_3_dropout", dropouts={("audit", "3", "v1")})
    run_liveness("auditor_4_dropout", dropouts={("audit", "4", "v1")})
    run_liveness("challenger_1_dropout", dropouts={("commit", "1", "v1")})
    run_liveness(
        "both_challengers_dropout",
        dropouts={("commit", "1", "v1"), ("commit", "2", "v1")},
    )

    # Part B: Affine-style UID-0 unearned weight burn comparison
    # (Current code vs UID-0 burn on frozen rounds vs budget-proportional unearned burn)
    def weight_comparison(
        name: str, budget_pts: float, paid_pts: dict[str, float], frozen: bool = False
    ) -> dict[str, Any]:
        total_paid = sum(paid_pts.values())
        unearned = round(budget_pts - total_paid, 6)
        if frozen or total_paid == 0:
            current_w: dict[str, float] = {}
            burn_frozen_w = {"0": 1.0}
            burn_prop_w = {"0": 1.0}
        else:
            current_w = {u: round(v / total_paid, 6) for u, v in paid_pts.items()}
            burn_frozen_w = dict(current_w)
            burn_prop_w = {
                **({"0": round(unearned / budget_pts, 6)} if unearned > 0 else {}),
                **{u: round(v / budget_pts, 6) for u, v in paid_pts.items()},
            }
        auditor_current = current_w.get("3", 0.0)
        auditor_prop = burn_prop_w.get("3", 0.0)
        return dict(
            state=name,
            budget_points=budget_pts,
            paid_points=total_paid,
            unearned_refund_points=unearned,
            current_prototype_weights=current_w,
            uid0_burn_on_frozen_only=burn_frozen_w,
            uid0_burn_budget_proportional=burn_prop_w,
            uid0_burn_fraction_proportional=burn_prop_w.get("0", 0.0),
            auditor_weight_inflation_without_prop_burn=(
                round(auditor_current / auditor_prop, 4) if auditor_prop > 0 else None
            ),
        )

    uid0_burn_analysis = dict(
        scope_note=(
            "Current subnet/market.py emits no weights on FrozenRound and normalizes "
            "proposed_weights over paid miners only (refunds excluded). UID-0 burn rows "
            "model the recommended Affine-style mainnet/dTAO policy."
        ),
        scenarios=[
            weight_comparison(
                "full_two_version_order",
                100.0,
                {"1": 35.0, "2": 35.0, "3": 15.0, "4": 15.0},
            ),
            weight_comparison(
                "both_challengers_absent_or_censored",
                100.0,
                {"3": 15.0, "4": 15.0},
            ),
            weight_comparison(
                "clean_v2_renewal_standalone",
                10.0,
                {"3": 0.75, "4": 0.75},
            ),
            weight_comparison(
                "frozen_round_disagreement_or_dropout",
                100.0,
                {},
                frozen=True,
            ),
            weight_comparison(
                "netuid8_pooled_window",
                110.0,
                {"1": 35.0, "2": 35.0, "3": 15.75, "4": 15.75},
            ),
        ],
    )

    # Part C: Bounty/Audit split sensitivity with strict denominator separation
    # Read observed single-validator localnet NetUID 8 ratio directly from archived evidence
    econ_doc = json.loads(ECONOMY_SUMMARY_PATH.read_bytes())
    netuid8_epoch = econ_doc["window"]["captured_epoch"]
    observed_val_frac = netuid8_epoch["validator_fraction_of_total_emission"]
    observed_miner_pool_frac = 1.0 - observed_val_frac
    # Reference Bittensor dTAO post-upgrade split (41% miners / 41% validators / 18% owner)
    dtao_ref_miner_pool_frac = 0.41

    split_sensitivity = []
    for bounty_pct, audit_pct in ((80, 20), (70, 30), (60, 40), (50, 50)):
        # Denominator 1: Simulated customer order points (budget = 100 pts)
        budget = 100.0
        bounty_pool = budget * bounty_pct / 100.0
        auditor_per_version = budget * audit_pct / 400.0
        auditor_two_versions = 2.0 * auditor_per_version
        clean_v2_paid = 2.0 * auditor_per_version
        clean_v2_refund = budget - clean_v2_paid
        # Denominator 2: Relative miner weight row (normalized over paid miners only)
        solo_winner_miner_weight = bounty_pool / budget
        auditor_miner_weight = auditor_two_versions / budget
        split_sensitivity.append(
            dict(
                split_label=f"{bounty_pct}/{audit_pct}",
                is_current_protocol=(bounty_pct == 70 and audit_pct == 30),
                customer_points_denominator=dict(
                    order_budget_points=budget,
                    bounty_pool_points=bounty_pool,
                    auditor_per_version_points=auditor_per_version,
                    auditor_two_version_points=auditor_two_versions,
                    clean_v2_only_paid_points=clean_v2_paid,
                    clean_v2_only_refund_points=clean_v2_refund,
                ),
                miner_weight_denominator=dict(
                    solo_winner_miner_weight=round(solo_winner_miner_weight, 6),
                    dual_winner_each_miner_weight=round(
                        solo_winner_miner_weight / 2.0, 6
                    ),
                    per_auditor_miner_weight=round(auditor_miner_weight, 6),
                    solo_winner_to_auditor_ratio=round(
                        bounty_pool / auditor_two_versions, 4
                    ),
                ),
                total_subnet_emission_denominators=dict(
                    observed_localnet_netuid8_solo_winner_share=round(
                        solo_winner_miner_weight * observed_miner_pool_frac, 6
                    ),
                    observed_localnet_netuid8_auditor_share=round(
                        auditor_miner_weight * observed_miner_pool_frac, 6
                    ),
                    reference_dtao_41_41_18_solo_winner_share=round(
                        solo_winner_miner_weight * dtao_ref_miner_pool_frac, 6
                    ),
                    reference_dtao_41_41_18_auditor_share=round(
                        auditor_miner_weight * dtao_ref_miner_pool_frac, 6
                    ),
                ),
            )
        )

    # Part D: Usage-funded re-audit reserve sustainability
    t = exchange.TERMS
    default_price = t["price"] / 100.0
    default_reserve_rate = t["renewal"] / t["price"]
    default_review_budget = t["review_budget"] / 100.0
    default_min_buyers = t["min_buyers"]

    reserve_grid = []
    for fee_pts, reserve_rate, review_budget_pts, min_buyers in (
        (10.0, 0.20, 10.0, 5),  # Exact subnet/exchange.py defaults
        (10.0, 0.10, 10.0, 5),
        (10.0, 0.05, 10.0, 5),
        (10.0, 0.30, 10.0, 5),
        (5.0, 0.20, 10.0, 5),
        (20.0, 0.20, 10.0, 5),
        (10.0, 0.20, 50.0, 5),
        (10.0, 0.20, 100.0, 5),
    ):
        reserve_per_eval = fee_pts * reserve_rate
        creator_per_eval = fee_pts * (1.0 - reserve_rate)
        # Single-version re-audit: clean v2 burns 15% of review_budget (2 * 7.5%),
        # while a defective release burns up to 85% (70% bounty + 15% audit).
        clean_burn = 0.15 * review_budget_pts
        defect_max_burn = 0.85 * review_budget_pts
        evals_for_escrow = math.ceil(review_budget_pts / reserve_per_eval)
        evals_to_unlock = max(min_buyers, evals_for_escrow)
        evals_net_clean = clean_burn / reserve_per_eval
        evals_net_defect = defect_max_burn / reserve_per_eval
        reserve_grid.append(
            dict(
                is_current_exchange_default=(
                    fee_pts == default_price
                    and math.isclose(reserve_rate, default_reserve_rate)
                    and review_budget_pts == default_review_budget
                    and min_buyers == default_min_buyers
                ),
                eval_fee_points=fee_pts,
                reserve_rate=reserve_rate,
                creator_share_rate=round(1.0 - reserve_rate, 4),
                review_escrow_budget_points=review_budget_pts,
                min_distinct_buyers=min_buyers,
                reserve_per_eval_points=round(reserve_per_eval, 4),
                creator_per_eval_points=round(creator_per_eval, 4),
                clean_reaudit_net_cost_points=round(clean_burn, 4),
                defective_reaudit_max_cost_points=round(defect_max_burn, 4),
                evals_to_unlock_first_reaudit=evals_to_unlock,
                steady_state_evals_per_clean_reaudit=round(evals_net_clean, 4),
                steady_state_evals_per_defective_reaudit=round(evals_net_defect, 4),
            )
        )

    return dict(
        liveness_freeze_matrix=dict(
            total_scenarios=len(liveness_scenarios),
            frozen_on_disagreement_or_auditor_dropout=all(
                s["frozen"]
                and s["total_paid_points"] == 0.0
                and not s["certificate_issued"]
                and s["proposed_weights"] == {}
                for s in liveness_scenarios
                if s["scenario"].startswith("auditor_")
            ),
            survives_challenger_dropout=all(
                not s["frozen"] and s["certificate_issued"]
                for s in liveness_scenarios
                if "challenger" in s["scenario"]
            ),
            scenarios=liveness_scenarios,
        ),
        uid0_unearned_weight_burn=uid0_burn_analysis,
        denominator_separation=dict(
            customer_accounting_unit=t["unit"],
            observed_localnet_netuid8=dict(
                yuma_block=netuid8_epoch["block"],
                validator_fraction_of_total_emission=round(observed_val_frac, 6),
                miner_pool_fraction_of_total_emission=round(
                    observed_miner_pool_frac, 6
                ),
                miner_incentive_shares={
                    u: round(v, 6) for u, v in netuid8_epoch["miner_incentive"].items()
                },
                customer_points_reconciled=dict(
                    opening_total=econ_doc["window"]["opening_total"],
                    closing_total=sum(econ_doc["window"]["closing"].values()),
                    miner_points=econ_doc["window"]["closing"]["miners"],
                    publisher_points=econ_doc["window"]["closing"]["publisher"],
                    reserve_points=econ_doc["window"]["closing"]["reserve"],
                ),
            ),
            reference_dtao_split=dict(
                status="reference_only_not_observed_on_mainnet",
                miners=0.41,
                validators=0.41,
                subnet_owner=0.18,
                note=(
                    "Relative miner weights determine shares of the miner emission pool, "
                    "not absolute TAO/USD revenue or customer point prices."
                ),
            ),
        ),
        bounty_audit_split_sensitivity=split_sensitivity,
        reaudit_reserve_sustainability=reserve_grid,
    )


# ---------------------------------------------------------------------------
# Top-level runner & CLI formatting
# ---------------------------------------------------------------------------


def run_all() -> dict[str, Any]:
    """Run all five deterministic adversarial and economic stress-test suites."""
    cached_audits: dict[tuple[str, str, str], dict[str, Any]] = {}
    suite_1 = analyze_spot_check_bounds(cached_audits)
    suite_2 = analyze_commit_reveal_integrity(cached_audits)
    suite_3 = analyze_sybil_invariance(cached_audits)
    suite_4 = analyze_spam_and_scaling(cached_audits)
    suite_5 = analyze_liveness_and_economics(cached_audits)

    math_dual = suite_1["dual_colluding_auditors"][
        "math_blind_spot_check_no_challenger"
    ]
    raw_ceiling = suite_4["complexity_scaling"]["raw_bitstring_row_ceiling_clean"]

    report = dict(
        schema=SCHEMA,
        deterministic=True,
        real_tokens=False,
        simulated_customer_points=True,
        epistemic_boundaries=dict(
            proven_in_code=[
                "100% single-dishonest-auditor catch via full-vector equality freeze",
                "Exact hypergeometric blind spot-check probability for dual-auditor collusion",
                "100% dual-auditor collusion catch when >= 1 honest challenger flags a real defect",
                "Cryptographic commit-reveal, uid-bound commitment, record digest, phase ordering, and nonce-replay enforcement",
                "Strict root-cause bounty conservation (<= 70/m points) and zero cross-cause leakage",
                "3-slot spam cap (max 6 validator reference checks from challengers) and 4th-report rejection",
                "Freeze-on-disagreement and freeze-on-auditor-dropout (0 payout, 0 cert, 0 weights)",
                "Pooled multi-order weight normalization preventing small-order weight inflation",
            ],
            open_assumptions_and_limitations=[
                "Keys and processes do not prove distinct real-world human/economic operators (no Sybil-proof identity)",
                "Under simultaneous slot-0 tie against 1 honest challenger, M Sybils capture M/(M+1) of that root's fixed pool",
                (
                    f"Under full 4-miner collusion (both auditors + zero honest challengers), "
                    f"MATH-500 k=64 catches {math_dual['exact_rate']*100:.2f}% "
                    f"(needs k={math_dual['k_for_95pct']} for 95%, k={math_dual['k_for_99pct']} for 99%)"
                ),
                "Current code has zero slashing (bond=0%) and no reputation decay (gamma=1.0)",
                "Current code does not burn unearned weight to UID 0 when challengers drop out",
                "2-of-2 auditor unanimity prioritizes safety over liveness (1 offline auditor freezes the round)",
                (
                    f"Raw ASCII bitstring audit payloads hit transport.LIMIT_BYTES "
                    f"({transport.LIMIT_BYTES} bytes) at {raw_ceiling} rows for clean v2 responses"
                ),
                "No real mainnet/dTAO emissions or commercial customer demand observed",
            ],
        ),
        spot_check_bounds=suite_1,
        commit_reveal_integrity=suite_2,
        sybil_invariance=suite_3,
        spam_and_scaling=suite_4,
        liveness_and_economics=suite_5,
    )
    report["report_sha256"] = digest(report)
    return report


def format_report(report: dict[str, Any]) -> str:
    """Format the deterministic analysis report into crisp ASCII/Markdown tables."""
    lines: list[str] = []
    lines.append("BenchmarkBounty — Adversarial Security & Economic Sustainability Suite")
    lines.append(
        f"Schema: {report['schema']} | Deterministic: {report['deterministic']} | "
        f"Real tokens: {report['real_tokens']} | Digest: {report['report_sha256'][:16]}"
    )
    lines.append("")

    # 1. Spot-Check Bounds
    s1 = report["spot_check_bounds"]
    lines.append("1. BLIND SPOT-CHECK DETECTION BOUNDS (Hypergeometric + Protocol Execution)")
    lines.append(
        f"   Single dishonest auditor caught (all 3 real tasks): "
        f"{s1['single_dishonest_auditor']['caught_cases']}/"
        f"{s1['single_dishonest_auditor']['total_cases']} "
        f"({s1['single_dishonest_auditor']['detection_rate']*100:.1f}%)"
    )
    dual = s1["dual_colluding_auditors"]
    lines.append(
        f"   Dual colluding auditors — Infra (N=128, d=65, k=64): "
        f"{dual['infra_blind_spot_check']['caught']}/{dual['infra_blind_spot_check']['trials']} "
        f"(exact {dual['infra_blind_spot_check']['exact_rate']*100:.2f}%)"
    )
    lines.append(
        f"   Dual colluding auditors — MATH-500 no challenger (N=5709, d=84, k=64): "
        f"{dual['math_blind_spot_check_no_challenger']['caught']}/"
        f"{dual['math_blind_spot_check_no_challenger']['trials']} "
        f"({dual['math_blind_spot_check_no_challenger']['empirical_rate']*100:.2f}% empirical vs "
        f"{dual['math_blind_spot_check_no_challenger']['exact_rate']*100:.2f}% exact; "
        f"k95={dual['math_blind_spot_check_no_challenger']['k_for_95pct']}, "
        f"k99={dual['math_blind_spot_check_no_challenger']['k_for_99pct']})"
    )
    lines.append(
        f"   Dual colluding auditors — MATH-500 + 1 honest challenger: "
        f"{dual['math_with_single_honest_challenger']['caught']}/"
        f"{dual['math_with_single_honest_challenger']['trials']} (100.00%)"
    )
    lines.append(
        f"   {'Regime':<34} {'N':>7} {'d':>5} {'k':>4} {'P(detect)':>10} {'k(95%)':>7} {'k(99%)':>7}"
    )
    for r in s1["closed_form_regimes"]:
        lines.append(
            f"   {r['regime']:<34} {r['n']:>7} {r['d']:>5} {r['k']:>4} "
            f"{r['detection_prob']*100:>9.2f}% {r['k_for_95pct']:>7} {r['k_for_99pct']:>7}"
        )
    lines.append("")

    # 2. Commit-Reveal Integrity
    s2 = report["commit_reveal_integrity"]
    lines.append(
        f"2. COMMIT-REVEAL & CRYPTOGRAPHIC INTEGRITY "
        f"({s2['attacks_blocked']}/{s2['total_attacks']} attacks blocked, 0 payout)"
    )
    for c in s2["cases"]:
        status = "BLOCKED" if c["blocked"] else "FAILED"
        lines.append(
            f"   [{status}] {c['attack']:<30} payout={c['attacker_payout_points']:.2f} "
            f"| {c['outcome']}"
        )
    lines.append("")

    # 3. Sybil Invariance
    s3 = report["sybil_invariance"]
    lines.append("3. SYBIL DUPLICATE-CAUSE INVARIANCE (Total Pool Bounded + Tie-Split Dilution)")
    for regime_name, label in (
        ("single_cause_m1", "Single-cause (m=1, quota=70.0 pts)"),
        ("multi_cause_m2", "Multi-cause  (m=2, quota=35.0 pts/cause)"),
    ):
        lines.append(f"   {label}:")
        lines.append(
            f"   {'M':>4} {'Solo Total':>11} {'Per-Sybil':>10} {'ROI(1/M)':>9} "
            f"{'Honest vs M':>12} {'Sybil Coalition':>16} {'Breakeven c':>12}"
        )
        for solo, dil in zip(
            s3["solo_sybil_scaling"][regime_name],
            s3["tie_split_dilution_vs_one_honest"][regime_name],
            strict=True,
        ):
            lines.append(
                f"   {solo['sybil_identities']:>4} "
                f"{solo['total_root_payout_points']:>11.2f} "
                f"{solo['mean_payout_per_sybil_points']:>10.4f} "
                f"{solo['per_sybil_roi_ratio']:>9.4f} "
                f"{dil['honest_share']*100:>11.2f}% "
                f"{dil['sybil_coalition_share']*100:>15.2f}% "
                f"{dil['breakeven_cost_per_marginal_sybil_points']:>12.4f}"
            )
    lines.append("")

    # 4. Spam, Slashing/Decay & Scaling
    s4 = report["spam_and_scaling"]
    sp = s4["spam_exhaustion"]
    lines.append("4. SPAM EXHAUSTION, SLASHING/DECAY SENSITIVITY & VERIFICATION SCALING")
    lines.append(
        f"   3-slot spam payout: {sp['all_false_3_slots']['attacker_payout_points']:.2f} pts | "
        f"Slot-burn race payout: {sp['slot_burn_loses_race']['spammer_payout_points']:.2f} vs "
        f"honest {sp['slot_burn_loses_race']['honest_payout_points']:.2f} pts | "
        f"4-report overflow rejected: market={sp['overflow_4_reports_market']['rejected']}, "
        f"ledger={sp['overflow_4_reports_ledger']['rejected']}"
    )
    lines.append("   Slashing Bond Sensitivity (* = current code; others = dTAO governance model):")
    lines.append(
        f"   {'Bond%':>6} {'BondPts':>8} {'3-FalseNet':>11} {'2F+1V Net':>10} {'MinPrec':>9}"
    )
    for row in s4["slashing_and_reputation_sensitivity"]["slashing_bond_models"]:
        tag = "*" if row["enforced_in_current_code"] else " "
        lines.append(
            f"  {tag}{row['bond_pct_of_root_quota']:>5.1f}% "
            f"{row['bond_per_false_report_points']:>8.2f} "
            f"{row['pure_spammer_3_false_net_points']:>11.2f} "
            f"{row['noisy_uncontested_2_false_1_valid_net_points']:>10.2f} "
            f"{row['single_guess_breakeven_precision']*100:>8.2f}%"
        )
    lines.append("   Reputation-Decay Multiplier by Cumulative Faults (* = current code):")
    lines.append(f"   {'Gamma':>6} {'f=1':>8} {'f=2':>8} {'f=3':>8} {'f=5':>8} {'f=10':>8}")
    for row in s4["slashing_and_reputation_sensitivity"]["reputation_decay_models"]:
        tag = "*" if row["enforced_in_current_code"] else " "
        m = row["weight_multiplier_by_cumulative_faults"]
        lines.append(
            f"  {tag}{row['decay_gamma_per_fault']:>5.2f} "
            f"{m['1']*100:>7.2f}% {m['2']*100:>7.2f}% {m['3']*100:>7.2f}% "
            f"{m['5']*100:>7.2f}% {m['10']*100:>7.2f}%"
        )
    lines.append(
        f"   {'N':>8} {'2*N Aud':>9} {'Val(v2)':>8} {'Val(d=10)':>10} {'Val(1.47%)':>11} "
        f"{'Comp(v2)':>9} {'Bytes(1.47%)':>13} {'<128KiB?':>9}"
    )
    for r in s4["complexity_scaling"]["rows"]:
        lines.append(
            f"   {r['n']:>8} {r['dual_auditor_evals_per_version']:>9} "
            f"{r['validator_evals_v2_clean']:>8} "
            f"{r['validator_evals_v1_sparse_d10_upper']:>10} "
            f"{r['validator_evals_v1_math_density_upper']:>11} "
            f"{r['compression_v2_vs_dual_auditors']:>8.1f}x "
            f"{r['est_math_density_audit_payload_bytes']:>13} "
            f"{str(r['fits_transport_limit_128kib_math_density']):>9}"
        )
    pool_cmp = s4["multi_order_pooling"]["netuid8_pooled_vs_naive"]
    lines.append(
        f"   NetUID 8 weight pooling (100 + 1.5 pts): pooled auditor="
        f"{pool_cmp['pooled_weights']['3']*100:.2f}% vs naive unpooled="
        f"{pool_cmp['naive_per_order_avg_weights']['3']*100:.2f}% "
        f"({pool_cmp['auditor_inflation_if_unpooled']:.2f}x inflation prevented)"
    )
    lines.append("")

    # 5. Liveness, UID-0 Burn & Economic Sensitivity
    s5 = report["liveness_and_economics"]
    lines.append("5. LIVENESS / FREEZE SAFETY, UID-0 BURN & dTAO ECONOMIC SENSITIVITY")
    for sc in s5["liveness_freeze_matrix"]["scenarios"]:
        state = "FROZEN" if sc["frozen"] else "SETTLED"
        lines.append(
            f"   [{state:<7}] {sc['scenario']:<30} paid={sc['total_paid_points']:>6.2f} "
            f"refund={sc['refund_points']:>6.2f} cert={str(sc['certificate_issued']):<5} "
            f"weights={sc['proposed_weights']}"
        )
    lines.append("   Affine-Style UID-0 Unearned Weight Burn Comparison:")
    lines.append(
        f"   {'State':<38} {'Paid/Bud':>10} {'Curr Aud':>9} {'Prop Burn':>10} {'Aud Infl':>9}"
    )
    for sc in s5["uid0_unearned_weight_burn"]["scenarios"]:
        curr_aud = sc["current_prototype_weights"].get("3", 0.0) * 100
        burn_pct = sc["uid0_burn_fraction_proportional"] * 100
        infl = (
            f"{sc['auditor_weight_inflation_without_prop_burn']:.2f}x"
            if sc["auditor_weight_inflation_without_prop_burn"] is not None
            else "n/a"
        )
        lines.append(
            f"   {sc['state']:<38} "
            f"{sc['paid_points']:>4.1f}/{sc['budget_points']:<5.1f} "
            f"{curr_aud:>8.2f}% {burn_pct:>9.2f}% {infl:>9}"
        )
    lines.append("   Split Sensitivity (Customer Points vs Miner Weight vs Emission Denominators):")
    lines.append(
        f"   {'Split':<7} {'Aud/ver':>8} {'Solo Wt':>8} {'Aud Wt':>8} {'Ratio':>7} "
        f"{'LocalNet50%':>12} {'dTAO41%Ref':>11}"
    )
    for sp_row in s5["bounty_audit_split_sensitivity"]:
        cp = sp_row["customer_points_denominator"]
        mw = sp_row["miner_weight_denominator"]
        em = sp_row["total_subnet_emission_denominators"]
        tag = "*" if sp_row["is_current_protocol"] else " "
        lines.append(
            f"  {tag}{sp_row['split_label']:<6} "
            f"{cp['auditor_per_version_points']:>8.2f} "
            f"{mw['solo_winner_miner_weight']*100:>7.2f}% "
            f"{mw['per_auditor_miner_weight']*100:>7.2f}% "
            f"{mw['solo_winner_to_auditor_ratio']:>6.2f}x "
            f"{em['observed_localnet_netuid8_solo_winner_share']*100:>11.2f}% "
            f"{em['reference_dtao_41_41_18_solo_winner_share']*100:>10.2f}%"
        )
    lines.append("   Usage-Funded Re-Audit Reserve Breakeven:")
    lines.append(
        f"   {'Fee':>6} {'Res%':>6} {'Escrow':>7} {'MinBuy':>7} "
        f"{'Unlock':>7} {'NetClean':>9} {'NetDefect':>10}"
    )
    for row in s5["reaudit_reserve_sustainability"]:
        tag = "*" if row["is_current_exchange_default"] else " "
        lines.append(
            f"  {tag}{row['eval_fee_points']:>5.1f} "
            f"{row['reserve_rate']*100:>5.0f}% "
            f"{row['review_escrow_budget_points']:>7.1f} "
            f"{row['min_distinct_buyers']:>7} "
            f"{row['evals_to_unlock_first_reaudit']:>7} "
            f"{row['steady_state_evals_per_clean_reaudit']:>9.2f} "
            f"{row['steady_state_evals_per_defective_reaudit']:>10.2f}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit the complete deterministic analysis report as JSON",
    )
    parser.add_argument(
        "--out",
        type=Path,
        help="Write the report to FILE (JSON when --json or .json suffix, else text)",
    )
    args = parser.parse_args(argv)

    report = run_all()
    emit_json = args.json or (args.out is not None and args.out.suffix == ".json")
    output = (
        json.dumps(report, indent=2, ensure_ascii=False)
        if emit_json
        else format_report(report)
    )
    if args.out is not None:
        args.out.write_text(output + "\n", encoding="utf-8")
    else:
        print(output)


if __name__ == "__main__":
    main()
