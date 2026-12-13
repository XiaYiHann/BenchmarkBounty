# Benchmark Bounty

**Benchmark 社区认证与激励子网** · Bittensor Track 1 · Build a Subnet · 数据与模型评估 · **EthanXIA**

**Who benchmarks the benchmarks?** A community certification and incentive subnet for AI benchmarks. A publisher funds an audit. Miners submit evidence. A validator replays the decisions, pays each confirmed cause once and issues a revocable certificate for the repaired version.

[Watch the 48-second film](https://github.com/XiaYiHann/BenchmarkBounty/raw/refs/heads/main/promo/Benchmark-Bounty.mp4) · [Film source](promo/README.md) · [7-slide deck](pitch/Benchmark-Bounty-Track1.pdf) · [中文讲稿](pitch/README.md) · [中文提案](PROPOSAL.md) · [Audit evidence](evidence/vsr/README.md) · [84 changed decisions](evidence/vsr/differences.csv) · [Example receipt](evidence/vsr/receipt.json) · [Provenance](NOTICE.md)

## One letter, sixteen decisions

An integer is drawn uniformly from 1 to 100. What is the probability it is divisible by three?

| Recorded answer | Reference | VSR string match | Local exact value |
|---|---|---:|---:|
| `\frac{33}{100}` | `\dfrac{33}{100}` | 0 / 16 | 16 / 16 |

These are sixteen archived Qwen2.5-7B-Instruct responses to one MATH-500 question. The [VSR archive](https://huggingface.co/datasets/YYYYYYibo/VSR-MATH500-Qwen2.5-7B-Rollouts) explicitly describes its text-match result as preliminary. Our audit asks what changes when the buyer accepts equivalent rational values. It evaluates final numbers only. It makes no claim about intentional model behavior, official rankings or the quality of a reasoning trace.

| Evidence | Available | In scope | Text match | Exact match | Changed |
|---|---:|---:|---:|---:|---:|
| Qwen2.5 · public archive | 8,000 | 5,709 | 4,412 | 4,496 | 84 on 9 questions |
| Qwen3-8B · newly generated | 256 | 176 | 149 | 165 | 16 on 16 questions |

The first row covers 367 questions and one payable cause. The second uses a separate, fraction-enriched MATH sample with no exact question overlap after removing whitespace. 77 generations reached the token cap and three final answers were outside the supported syntax. We exclude these 80 cases. The rows use different samples and are unsuitable for comparing model performance.

## Run locally

Python 3.12 and [uv](https://docs.astral.sh/uv/) are sufficient. The first run installs dependencies. Subsequent replays work offline. No wallet, GPU, network registration or model API is needed.

```sh
git clone https://github.com/XiaYiHann/BenchmarkBounty.git
cd BenchmarkBounty
./start.sh
```

Open [the local workbench](http://127.0.0.1:8519). The interface is in Chinese. To use pip instead, create a Python 3.12 virtual environment, install `requirements.txt` and run `python -m streamlit run app.py` from the project root.

1. **一键复跑完整订单** replays the archive, three signed challenges, two audit rounds and five transfers. Inspect the CSV, JSON and certificate.
2. **现场对战** lets two local miners pick three records each from 1,297 text negatives using different strategies. Choose a seed to change the shared candidate order and the first mover. The same settlement rules apply.
3. **锁定预算并发布** opens the manual workflow. Submit the three preselected records, verify, audit twice and settle. Publish the local repair and repeat both audits. Refreshing an order resumes it. Revocation preserves the payment history.
4. **MiniMath** is a separate synthetic example where the model ranking flips. The public archive contains one model, so its audit concerns scores only.

![A completed local audit with a corrected score, the version certificate and a zero-balance reward ledger](docs/audit-receipt.png)

## Reproduce without a browser

Run in the project root after installation. Use a new filename for each receipt.

```sh
mkdir -p .scratch
.venv/bin/python vsr_trial.py --receipt .scratch/order.json
.venv/bin/python verify_receipt.py .scratch/order.json
.venv/bin/python competition.py --nova random --atlas round_robin --seed 0
.venv/bin/python worked_examples.py
.venv/bin/python -m experiment.evaluate --archive --check evidence/vsr/archive.json
.venv/bin/python -m experiment.evaluate --projection evidence/vsr/answers.json --check evidence/vsr/holdout.json
uv pip install --python .venv/bin/python -r requirements-dev.txt
.venv/bin/python -m pytest -q
```

The shipped [manual receipt](evidence/vsr/receipt.json), [miner race](evidence/vsr/race.json) and [second-machine replay](evidence/vsr/replication-receipt.json) are independently checkable with `verify_receipt.py`. It verifies the two-version demonstration format, recomputes decisions, checks the signed submissions and reconstructs transfers. An old exported copy cannot report later revocations.

## Mechanism and limits

A 100-point budget funds 70 for the first valid cause and 7.5 per complete auditor per version. Two auditors checking both versions receive 15 each, regardless of whether a problem is found. Duplicates and invalid objections receive zero. Unused points return to the publisher. See [settlement logic](rewards.py) and [transaction rules](service.py).

Bittensor SDK signing and local signature checks are real. Identities are temporary and simulated in one process. The SQLite ledger uses integer hundredths of a point. It sends no tokens, submits no chain weights and operates no live subnet. Only the two built-in datasets are accepted. This is a single-user demo intended for localhost.

The [equal-submission comparison](evidence/vsr/README.md) tests strategies for selecting evidence. It does not establish a benefit from decentralization. See [external studies](evidence/README.md) for the five separate background cases.

## License

Original code and documentation are [MIT](LICENSE). Third-party datasets and software retain their terms. See [NOTICE.md](NOTICE.md).
