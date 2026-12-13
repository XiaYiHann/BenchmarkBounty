# How much support does a certificate have?

One certificate describes one audit. A cautious buyer may require at least **two teams with no shared signing keys**. This optional buyer policy checks existing evidence, without changing any historical certificate, charge, award or Yuma row.

[Seven pinned receipts](registry.json) · [At issuance](at-issuance.json) · [With an example notice](after-notice.json) · [Verifier](../../subnet/community.py)

| Versioned asset | Findings on v1 | Teams supporting v2 at issuance | After the example notice |
|---|---|---:|---:|
| Numerical equivalence, MATH-500 | Blocked | 3 | 3 |
| 32-token deadline | Blocked | 3 | 2 |
| Synthetic two-hit retrieval | Blocked | 1 | 1 |

A single passing retrieval audit remains visible but falls short of this buyer's policy. Withdrawing one infrastructure endorsement removes its vote. Two others remain valid under the example policy. A confirmed unresolved cause against the same release blocks acceptance, even with two positive reports. Earlier findings stay attached to v1.

## How a decision is derived

1. Verify the curated registry digest and each signed order, worker transcript, certificate, contribution ledger and recorded chain observation. Match the issuer, NetUID and BLAKE2b commitment to the registry entry. The [funded batch](../economy/window.json) contains a fresh infrastructure launch and a re-audit of an older MATH release. Each is counted only against its own scope.
2. Group reports by the exact benchmark manifest and grading version. The manifest includes data and grading hashes. Different buyers, budgets or order IDs can share that scope. A vote requires complete coverage by the two assigned reviewers and a certificate for that version.
3. Remove any endorsement targeted by a supplied, authenticated withdrawal. Deduplicate repeated orders. Select the largest set of endorsements whose validator and four worker keys do not overlap across teams. Keep unresolved findings as a veto and return the supporting records for inspection.
4. Read the `status` field. Only `meets_two_team_policy` qualifies. A policy decision is a deterministic summary of other people's signed records. It confers no additional on-chain authority.

All participants in the experiment were controlled by one operator. A second read of a node provides no new endorsement. Repeated reads, copied reports and overlapping teams cannot manufacture additional votes here. The registry is a local selection of archived development runs. It cannot ensure external identity independence, discover missing reports or learn of future withdrawals. The NetUIDs refer to two separate development chain histories. Each subnet had one validator.

## Verify both cases

```sh
python -m subnet.community --check
python -m subnet.community --example-withdrawal --check
python -m pytest -q tests/test_community.py
```

The example notice is [a signed detached withdrawal](../settlement/revoked.json) from the standalone v2 run. It is supplied explicitly. Archived receipts retain their original financial history.
