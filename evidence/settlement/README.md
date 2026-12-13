# Paying for an audit without buying a pass

The two standalone orders use the same [128 measured scheduling records](../infra/README.md) and the same simulated budget of 100. Each buys one version. The assignments, issuer keys and subnet registrations are separate. Neither order contributes to the [funded window](../economy/README.md).

| Local chain B | Test | Decision | To challenge miners | To auditors | Refund |
|---|---|---|---:|---:|---:|
| [NetUID 5](v1.json) · [readback](v1.read.json) | v1 gives credit on first token | Withheld for 65 discrepancies, one cause | 35 + 35 | 7.5 + 7.5 | 15 |
| [NetUID 10](v2.json) · [readback](v2.read.json) | v2 requires all 32 tokens by the deadline | Issued at snapshot, zero discrepancies | 0 | 7.5 + 7.5 | 85 |

The original two-version allocation reserves 70% for approved causes and 7.5% per complete audit per release. A single-version order leaves the other release's 15% unspent. The two challengers on v1 share one simultaneous award. The two auditors receive the same fee whether they agree that a release passes or fails. A missing or conflicting review freezes the order. Chain weights are relative to actual miner contributions within each experiment. Do not compare absolute protocol emission across these two independent subnets.

NetUID 5 wrote weights at 6260, committed at 6268 and recorded Yuma at 6302. NetUID 10 wrote weights at 10585, committed at 10593 and recorded Yuma at 10621. In the latter, only the two reviewers earned miner incentives. All amounts above are simulated points. The development authority used public test identities.

## Check the three outcomes

From the repository root after [setup](../../subnet/README.md#run-the-evidence-first), run the following read-only checks.

```sh
python -m subnet --verify evidence/settlement/v1.json
python -m subnet --verify evidence/settlement/v2.json
python -m subnet --verify evidence/settlement/v2.json --revocation evidence/settlement/revoked.json
```

The first returns `withheld`. The second returns `issued_at_snapshot`. The third authenticates a [detached notice](revoked.json) against this certificate and its issuer and returns `revoked`. The historical transfers do not change. The notice is a demonstration of an off-chain withdrawal. It is not registered on a public chain. A verifier needs the notice to know of it.

To create new orders on loopback, choose fresh filenames. The budget accepts whole multiples of 10 from 10 through 10,000. A new issuer holds a temporary key only during that run.

```sh
mkdir -p .scratch
python -m subnet --task inference-deadline --single-version v1 --budget 100 --out .scratch/bad.json
python -m subnet --task inference-deadline --single-version v2 --budget 10 --out .scratch/clean.json --example-revocation .scratch/withdrawn.json
python -m subnet --verify .scratch/clean.json --revocation .scratch/withdrawn.json
```

## Reproducibility note

A previous chain attempt (local NetUID 9) stopped after inclusion because the initial state was incomplete. At block 10176 five participants were registered while `StakeWeight` still held four entries. At 10178 the next Yuma step produced five. The writer now [waits](../../subnet/localchain.py) for a finalized Yuma step after enrollment before taking the first complete observation, then waits a further full tempo. The [regression test](../../tests/test_epoch_boundary.py) also checks that a truncated historical vector still fails. The clean receipt above is from a fresh successful run.
