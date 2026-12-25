"""Deterministic tests for the adversarial security and economic analysis suite."""

from __future__ import annotations

import json
import math
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

import pytest

from bounty.protocol import ROOT
from subnet import adversarial, exchange, market, tasks, transport

PYTHON = sys.executable


@pytest.fixture(scope="module")
def full_report():
    return adversarial.run_all()


# ---------------------------------------------------------------------------
# 1. Exact hypergeometric bounds & spot-check protocol verification
# ---------------------------------------------------------------------------


def test_hypergeometric_exact_identities_and_edge_cases():
    assert adversarial.hypergeometric_detection_prob(100, 0, 64) == 0.0
    assert adversarial.hypergeometric_detection_prob(100, 10, 0) == 0.0
    assert adversarial.hypergeometric_detection_prob(128, 65, 64) == 1.0
    assert adversarial.hypergeometric_detection_prob(8, 4, 8) == 1.0
    assert adversarial.hypergeometric_detection_prob(128, 1, 64) == pytest.approx(0.5)

    # Verify exact math.comb formula on real MATH-500 regime (N=5709, d=84, k=64)
    expected = float(Fraction(1, 1) - Fraction(math.comb(5709 - 84, 64), math.comb(5709, 64)))
    assert adversarial.hypergeometric_detection_prob(5709, 84, 64) == pytest.approx(
        expected, rel=1e-12
    )
    assert expected == pytest.approx(0.614795, abs=1e-5)

    # Verify required_sample_size minimality: k* meets target, k*-1 falls below
    for n, d, target in (
        (5709, 84, 0.95),
        (5709, 84, 0.99),
        (128, 65, 0.95),
        (128, 65, 0.99),
        (1000, 10, 0.95),
        (100000, 1000, 0.99),
    ):
        k_star = adversarial.required_sample_size(n, d, target)
        assert adversarial.hypergeometric_detection_prob(n, d, k_star) >= target
        if k_star > 1:
            assert adversarial.hypergeometric_detection_prob(n, d, k_star - 1) < target

    assert adversarial.required_sample_size(5709, 84, 0.95) == 199
    assert adversarial.required_sample_size(5709, 84, 0.99) == 303
    assert adversarial.required_sample_size(128, 65, 0.95) == 5
    assert adversarial.required_sample_size(128, 65, 0.99) == 7

    # Invalid domain & bool-as-int inputs rejected
    for bad in (
        (0, 0, 0),
        (10, 11, 1),
        (10, 1, 11),
        (10, -1, 1),
        (True, 1, 1),
        (10, True, 1),
        (10, 1, False),
    ):
        with pytest.raises(ValueError):
            adversarial.hypergeometric_detection_prob(*bad)
    for bad in (
        (10, 0, 0.95),
        (10, 11, 0.95),
        (10, 1, 0.0),
        (10, 1, 1.1),
        (10, 1, float("nan")),
        (10, 1, True),
        (True, 1, 0.95),
    ):
        with pytest.raises(ValueError):
            adversarial.required_sample_size(*bad)


def test_spot_check_protocol_verification(full_report):
    s1 = full_report["spot_check_bounds"]
    single = s1["single_dishonest_auditor"]
    assert single["detection_rate"] == 1.0
    assert single["total_cases"] == 6
    assert single["caught_cases"] == 6
    for case in single["cases"]:
        assert case["caught_by_check_reviews"] is True
        assert case["caught_by_full_round"] is True
        assert case["payout_points"] == 0.0
        assert case["certificate_issued"] is False
        assert case["freeze_reason"] == "Disputed audit"

    dual = s1["dual_colluding_auditors"]
    assert dual["infra_blind_spot_check"]["empirical_rate"] == 1.0
    assert dual["infra_blind_spot_check"]["exact_rate"] == 1.0
    assert dual["math_with_single_honest_challenger"]["empirical_rate"] == 1.0
    assert dual["math_with_single_honest_challenger"]["exact_rate"] == 1.0

    # Empirical detection across 200 seeds on MATH-500 (no challenger) must lie
    # comfortably within 3 standard errors of exact hypergeometric probability.
    math_nc = dual["math_blind_spot_check_no_challenger"]
    p = math_nc["exact_rate"]
    se = math.sqrt(p * (1.0 - p) / math_nc["trials"])
    assert abs(math_nc["empirical_rate"] - p) <= 3.0 * se
    assert math_nc["k_for_95pct"] == 199
    assert math_nc["k_for_99pct"] == 303


# ---------------------------------------------------------------------------
# 2. Commit-reveal & cryptographic integrity
# ---------------------------------------------------------------------------


def test_commit_reveal_and_integrity_attacks_all_blocked(full_report):
    s2 = full_report["commit_reveal_integrity"]
    assert s2["baseline_verified"] is True
    assert s2["baseline_paid_points"] == {"1": 35.0, "2": 35.0, "3": 15.0, "4": 15.0}
    assert s2["total_attacks"] == 8
    assert s2["attacks_blocked"] == 8
    assert s2["all_blocked"] is True
    assert s2["all_attacker_payouts_zero"] is True

    by_name = {c["attack"]: c for c in s2["cases"]}
    expected_attacks = {
        "altered_salt",
        "payload_swap_frontrun",
        "replayed_commitment_cross_uid",
        "swapped_record_digest",
        "out_of_order_reveal",
        "phase_timestamp_overlap",
        "forged_draw_opening",
        "http_nonce_replay",
    }
    assert set(by_name) == expected_attacks
    for name in expected_attacks:
        assert by_name[name]["blocked"] is True
        assert by_name[name]["attacker_payout_points"] == 0.0


# ---------------------------------------------------------------------------
# 3. Sybil duplicate-cause invariance & tie-split dilution
# ---------------------------------------------------------------------------


def test_sybil_invariance_and_dilution_bounds(full_report):
    s3 = full_report["sybil_invariance"]
    exact = s3["exact_codebase_m2_checks"]
    assert exact["market_allocation_matches_generalization"] is True
    assert exact["infra_simultaneous_tie"]["total_bounty_points"] == 70.0
    assert exact["infra_simultaneous_tie"]["refund_points"] == 0.0
    assert exact["infra_staggered_duplicate"]["paid_points"] == {
        "1": 70.0,
        "3": 15.0,
        "4": 15.0,
    }
    assert exact["retrieval_single_cause_tie"]["total_bounty_points"] == 35.0
    assert exact["retrieval_single_cause_tie"]["refund_points"] == 35.0
    assert exact["retrieval_single_cause_tie"]["cross_cause_leakage_points"] == 0.0
    assert exact["bounty_ledger_rewards"]["claim_statuses"] == ["first", "duplicate"]
    assert exact["bounty_ledger_rewards"]["bounty_tx_count"] == 1
    assert exact["bounty_ledger_rewards"]["bounty_total_points"] == 70.0
    assert exact["bounty_ledger_rewards"]["duplicate_post_rejected"] is True

    for regime_name, quota in (("single_cause_m1", 70.0), ("multi_cause_m2", 35.0)):
        solo = s3["solo_sybil_scaling"][regime_name]
        dilution = s3["tie_split_dilution_vs_one_honest"][regime_name]
        assert [r["sybil_identities"] for r in solo] == [1, 2, 4, 8, 16]

        prev_per_sybil = float("inf")
        for r in solo:
            m = r["sybil_identities"]
            assert r["total_root_payout_points"] == quota
            assert r["cross_cause_leakage_points"] == 0.0
            assert r["conserved_exact_hundredths"] is True
            assert r["mean_payout_per_sybil_points"] == pytest.approx(quota / m, abs=1e-5)
            assert r["per_sybil_roi_ratio"] == pytest.approx(1.0 / m, abs=1e-6)
            assert r["mean_payout_per_sybil_points"] < prev_per_sybil
            prev_per_sybil = r["mean_payout_per_sybil_points"]

        for r in dilution:
            m = r["sybil_identities"]
            assert r["total_root_payout_points"] == quota
            assert r["honest_share"] == pytest.approx(1.0 / (m + 1), abs=1e-5)
            assert r["sybil_coalition_share"] == pytest.approx(m / (m + 1), abs=1e-5)
            assert r["breakeven_cost_per_marginal_sybil_points"] == pytest.approx(
                quota / (m * (m + 1)), abs=1e-5
            )

    # Disjoint challenger/auditor role enforcement in settle_n_challengers
    rd = adversarial.build_signed_round(tasks.RETRIEVAL, tag="test/disjoint-uids")
    res = market.settle(rd["spec"], rd["issuer"], rd["transcript"], rd["draws"])
    with pytest.raises(ValueError, match="disjoint"):
        adversarial.settle_n_challengers(
            rd["spec"], tasks.RETRIEVAL, res["versions"], {}, ("1", "3")
        )
    with pytest.raises(ValueError, match="distinct"):
        adversarial.settle_n_challengers(
            rd["spec"], tasks.RETRIEVAL, res["versions"], {}, ("1", "1")
        )


# ---------------------------------------------------------------------------
# 4. Spam exhaustion, slashing/decay sensitivity & verification scaling
# ---------------------------------------------------------------------------


def test_spam_exhaustion_slashing_and_scaling(full_report):
    s4 = full_report["spam_and_scaling"]
    sp = s4["spam_exhaustion"]
    assert sp["max_reports_cap"] == tasks.LIMIT == 3
    assert sp["validator_max_spam_ref_calls_v1"] == 6
    assert sp["validator_max_spam_ref_calls_v2"] == 0
    assert sp["all_false_3_slots"]["slots_consumed"] == 3
    assert sp["all_false_3_slots"]["statuses"] == ["rejected", "rejected", "rejected"]
    assert sp["all_false_3_slots"]["attacker_payout_points"] == 0.0
    assert sp["all_false_3_slots"]["refund_points"] == 70.0
    assert sp["slot_burn_loses_race"]["spammer_payout_points"] == 0.0
    assert sp["slot_burn_loses_race"]["honest_payout_points"] == 70.0
    assert sp["overflow_4_reports_market"]["rejected"] is True
    assert sp["overflow_4_reports_market"]["attacker_payout_points"] == 0.0
    assert sp["overflow_4_reports_ledger"]["rejected"] is True

    # Slashing bond and reputation decay clearly distinguish current code vs governance models
    slashing = s4["slashing_and_reputation_sensitivity"]["slashing_bond_models"]
    assert sum(1 for row in slashing if row["enforced_in_current_code"]) == 1
    assert slashing[0]["bond_pct_of_root_quota"] == 0.0
    assert slashing[0]["pure_spammer_3_false_net_points"] == 0.0
    for row in slashing[1:]:
        assert row["enforced_in_current_code"] is False
        assert row["pure_spammer_3_false_net_points"] < 0.0
        assert 0.0 < row["single_guess_breakeven_precision"] < 1.0

    decay = s4["slashing_and_reputation_sensitivity"]["reputation_decay_models"]
    assert sum(1 for row in decay if row["enforced_in_current_code"]) == 1
    assert decay[0]["decay_gamma_per_fault"] == 1.0
    for row in decay[1:]:
        assert row["enforced_in_current_code"] is False
        mult = row["weight_multiplier_by_cumulative_faults"]
        assert mult["1"] > mult["2"] > mult["3"] > mult["5"] > mult["10"] > 0.0

    # Scaling table covers required benchmark sizes and respects LIMIT_BYTES
    cs = s4["complexity_scaling"]
    assert cs["transport_limit_bytes"] == transport.LIMIT_BYTES == 131_072
    rows = cs["rows"]
    assert [r["n"] for r in rows] == [100, 1000, 5709, 50000, 100000]
    for r in rows:
        assert r["validator_evals_v2_clean"] == 64
        assert r["compression_v2_vs_dual_auditors"] == pytest.approx(
            (2 * r["n"]) / 64.0, abs=0.01
        )
    assert rows[-1]["compression_v2_vs_dual_auditors"] == 3125.0

    # Multi-order pooling matches NetUID 8 (34.4828 / 15.5172%) and prevents 2.09x inflation
    pool_cmp = s4["multi_order_pooling"]["netuid8_pooled_vs_naive"]
    assert pool_cmp["pooled_weights"]["1"] == pytest.approx(35.0 / 101.5, abs=1e-5)
    assert pool_cmp["pooled_weights"]["3"] == pytest.approx(15.75 / 101.5, abs=1e-5)
    assert pool_cmp["auditor_inflation_if_unpooled"] == pytest.approx(
        0.325 / (15.75 / 101.5), abs=1e-3
    )


# ---------------------------------------------------------------------------
# 5. Liveness / freeze, UID-0 burn, split sensitivity & reserve sustainability
# ---------------------------------------------------------------------------


def test_liveness_uid0_burn_and_economics(full_report):
    s5 = full_report["liveness_and_economics"]
    lv = s5["liveness_freeze_matrix"]
    assert lv["frozen_on_disagreement_or_auditor_dropout"] is True
    assert lv["survives_challenger_dropout"] is True
    by_sc = {sc["scenario"]: sc for sc in lv["scenarios"]}
    for name in (
        "auditor_disagreement",
        "auditor_disagreement_v1_single",
        "auditor_3_dropout",
        "auditor_4_dropout",
    ):
        assert by_sc[name]["frozen"] is True
        assert by_sc[name]["total_paid_points"] == 0.0
        assert by_sc[name]["certificate_issued"] is False
        assert by_sc[name]["proposed_weights"] == {}
    assert by_sc["both_challengers_dropout"]["frozen"] is False
    assert by_sc["both_challengers_dropout"]["proposed_weights"] == {"3": 0.5, "4": 0.5}

    # Affine-style UID-0 unearned weight burn scenarios
    burn_by_state = {
        sc["state"]: sc for sc in s5["uid0_unearned_weight_burn"]["scenarios"]
    }
    assert burn_by_state["frozen_round_disagreement_or_dropout"][
        "uid0_burn_on_frozen_only"
    ] == {"0": 1.0}
    assert burn_by_state["both_challengers_absent_or_censored"][
        "uid0_burn_budget_proportional"
    ] == {"0": 0.7, "3": 0.15, "4": 0.15}
    assert burn_by_state["both_challengers_absent_or_censored"][
        "auditor_weight_inflation_without_prop_burn"
    ] == pytest.approx(10 / 3, abs=1e-3)
    assert burn_by_state["netuid8_pooled_window"][
        "uid0_burn_fraction_proportional"
    ] == pytest.approx(8.5 / 110.0, abs=1e-5)

    # Denominator separation reconciled against archived evidence/economy/summary.json
    denom = s5["denominator_separation"]
    assert denom["observed_localnet_netuid8"]["yuma_block"] == 9457
    assert denom["observed_localnet_netuid8"]["customer_points_reconciled"] == {
        "opening_total": 250.0,
        "closing_total": 250.0,
        "miner_points": 101.5,
        "publisher_points": 88.0,
        "reserve_points": 20.5,
    }
    assert denom["reference_dtao_split"]["status"] == "reference_only_not_observed_on_mainnet"
    assert sum(
        denom["reference_dtao_split"][k] for k in ("miners", "validators", "subnet_owner")
    ) == pytest.approx(1.0)

    # Split sensitivity
    splits = {r["split_label"]: r for r in s5["bounty_audit_split_sensitivity"]}
    assert set(splits) == {"80/20", "70/30", "60/40", "50/50"}
    assert splits["70/30"]["is_current_protocol"] is True
    assert splits["70/30"]["customer_points_denominator"]["auditor_per_version_points"] == 7.5
    assert splits["70/30"]["miner_weight_denominator"]["solo_winner_miner_weight"] == 0.7
    assert (
        splits["70/30"]["total_subnet_emission_denominators"][
            "reference_dtao_41_41_18_solo_winner_share"
        ]
        == pytest.approx(0.7 * 0.41, abs=1e-5)
    )

    # Usage-funded re-audit reserve sustainability matches exchange.TERMS
    defaults = [
        r for r in s5["reaudit_reserve_sustainability"] if r["is_current_exchange_default"]
    ]
    assert len(defaults) == 1
    d0 = defaults[0]
    assert d0["eval_fee_points"] == exchange.TERMS["price"] / 100.0 == 10.0
    assert d0["reserve_rate"] == 0.2
    assert d0["evals_to_unlock_first_reaudit"] == 5
    assert d0["steady_state_evals_per_clean_reaudit"] == 0.75
    assert d0["steady_state_evals_per_defective_reaudit"] == 4.25


# ---------------------------------------------------------------------------
# 6. CLI contract, speed, determinism, schema, zero side-effects & doc sync
# ---------------------------------------------------------------------------


def test_cli_json_schema_determinism_speed_and_zero_side_effects(tmp_path):
    before_status = subprocess.check_output(
        ["git", "status", "--porcelain"], cwd=ROOT, text=True
    )

    t0 = time.perf_counter()
    p_text = subprocess.run(
        [PYTHON, "-m", "subnet.adversarial"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    elapsed_text = time.perf_counter() - t0
    assert elapsed_text < 5.0
    assert "BenchmarkBounty" in p_text.stdout
    assert "1. BLIND SPOT-CHECK DETECTION BOUNDS" in p_text.stdout
    assert "5. LIVENESS / FREEZE SAFETY" in p_text.stdout

    t1 = time.perf_counter()
    p_json1 = subprocess.run(
        [PYTHON, "-m", "subnet.adversarial", "--json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    elapsed_json = time.perf_counter() - t1
    assert elapsed_json < 5.0

    p_json2 = subprocess.run(
        [PYTHON, "-m", "subnet.adversarial", "--json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert p_json1.stdout == p_json2.stdout

    parsed = json.loads(p_json1.stdout)
    required_keys = {
        "schema",
        "deterministic",
        "real_tokens",
        "simulated_customer_points",
        "epistemic_boundaries",
        "spot_check_bounds",
        "commit_reveal_integrity",
        "sybil_invariance",
        "spam_and_scaling",
        "liveness_and_economics",
        "report_sha256",
    }
    assert set(parsed) == required_keys
    assert parsed["schema"] == adversarial.SCHEMA
    assert parsed["deterministic"] is True
    assert parsed["real_tokens"] is False
    assert parsed["simulated_customer_points"] is True

    # Verify --out writes identical JSON or text without polluting stdout
    out_json = tmp_path / "adversarial.json"
    p_out = subprocess.run(
        [PYTHON, "-m", "subnet.adversarial", "--json", "--out", str(out_json)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert p_out.stdout == ""
    assert out_json.read_text(encoding="utf-8") == p_json1.stdout

    out_txt = tmp_path / "adversarial.txt"
    p_out_txt = subprocess.run(
        [PYTHON, "-m", "subnet.adversarial", "--out", str(out_txt)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert p_out_txt.stdout == ""
    assert out_txt.read_text(encoding="utf-8") == p_text.stdout

    # Confirm zero repository side effects
    after_status = subprocess.check_output(
        ["git", "status", "--porcelain"], cwd=ROOT, text=True
    )
    assert after_status == before_status


def test_incentive_analysis_doc_matches_cli_numbers(full_report):
    doc_path = ROOT / "docs" / "INCENTIVE_ANALYSIS.md"
    assert doc_path.is_file(), "docs/INCENTIVE_ANALYSIS.md must exist"
    text = doc_path.read_text(encoding="utf-8")

    # Key exact numbers generated by subnet.adversarial must appear verbatim in the report
    math_dual = full_report["spot_check_bounds"]["dual_colluding_auditors"][
        "math_blind_spot_check_no_challenger"
    ]
    assert f"{math_dual['exact_rate']*100:.2f}%" in text  # 61.48%
    assert str(math_dual["k_for_95pct"]) in text  # 199
    assert str(math_dual["k_for_99pct"]) in text  # 303
    assert "131,072" in text or "131072" in text
    assert "130,739" in text
    assert "34.4828%" in text or "34.48%" in text
    assert "15.5172%" in text or "15.52%" in text
    assert "2.09x" in text
    assert "3.33x" in text
    assert full_report["report_sha256"][:16] in text
