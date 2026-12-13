# Benchmark Bounty · Trusted Evaluation for Everyone.

**EthanXIA** · Bittensor Track 1 · Build a Subnet · 数据与模型评估

**谁来评测 Benchmark？** 一家推理服务可在时限内响应所有请求，却没有一条按时交满买家要求的 32 个 token。我们把评分规则写成可复核的契约，奖励有效的缺陷证据和独立审计。买家能核对证书指向的版本、评分结果与奖励账本。

[可机读的回放结果](replay.json) · [完整回执](../economy/window.json) · [程序](../../subnet/demo.py) · [环境准备](../../subnet/README.md#run-the-evidence-first)

[观看 60 秒成片](../../promo/Benchmark-Bounty.mp4) · [七页 PDF](../../pitch/Benchmark-Bounty-Track1.pdf) · [中文提案](../../PROPOSAL.md) · [源码和安装](../../README.md)

## 从源码启动

这是本地可运行原型。首次安装需要 Python 3.12、uv 和网络。安装后可以离线运行。

```sh
git clone https://github.com/XiaYiHann/BenchmarkBounty.git
cd BenchmarkBounty
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements-dev.txt
. .venv/bin/activate
```

运行 `./start.sh` 可以在本机浏览器打开 `http://127.0.0.1:8519`。也可以直接运行下方命令，不必启动网页。

## Working MVP · 第 6 页的 35 秒

在项目根目录已安装依赖的 Python 环境中运行以下命令。现场不需要 GPU、外网、钱包或常驻服务器。

```sh
python -m subnet.demo
```

| 时间 | 指向哪一行 | 这一步能证明什么 |
|---|---|---|
| 0–7 秒 | Publish、Challenge | 买家要在 8.403 秒内收到 32 个 token。只看首个 token，128 次判定里有 65 次会变 |
| 7–15 秒 | Verify、Improve | 65 条归为同一根因。两名挑战者并列首位，平分 70 分，两名审计者合计得 30 分。轮转与串行从 64 比 32 变为 0 比 31 |
| 15–23 秒 | Certify、MATH-500 | 新版在约定范围内没有未解决差异。公开数学样本也可复核，5,709 个回答中已知差异从 84 降到 0 |
| 23–30 秒 | Use & Trade | 11 次模拟购买带来 110 分，发布方获得 88 分，复审核销 1.5 分，储备还有 20.5 分 |
| 30–35 秒 | PASS、ARCHIVE ONLY | 新签订单有独立摘要。历史区展示本地开发链第 9457 块的 Yuma 结果和两份读回记录 |

**现场实际运行**　4 个独立矿工进程与 1 个验证者使用临时密钥。两位挑战者先承诺再揭示。两位复核者对每版做完整检查。验证者核对证据、去重、结算、发证，并处理按次购买和一次历史 MATH 版本复审。评测输入为已保存的输出和计时，修复规则预先定义。每次运行会创建新的签名和订单标识。

**历史证据**　[首次 GPU 实验](../infra/README.md)、[新请求对照](../utility/README.md)、[MATH 初审](../vsr/README.md)与[链上权重](../economy/README.md)来自已经完成的实验。现场命令不会向链提交交易。开发链 NetUID 8 对应归档批次，不能拿来声称刚生成的新订单也已上链。

## 留存与回放

```sh
mkdir -p .scratch
python -m subnet.demo --out .scratch/on-stage.json
python -m subnet --verify .scratch/on-stage.json
python -m subnet.demo --replay
python -m subnet.demo --replay --json
```

第一条演示命令需要新文件名。第二条独立恢复刚生成的签名订单。最后两条只读归档，输出会标明 `SIGNED REPLAY` 或 `archived`。若现场环境不能启动新进程，可以直接用回放模式。

## 证据边界

- [单笔发证、拒证、撤销](../settlement/README.md)与[跨订单交叉核验](../community/README.md)是不同层次。密钥不同只能证明签名来源有别。实际演示由同一个团队操作。
- 100 分的 70/30 对应一次初审加修复复审。按次评测的 80/20 是额外的模拟计费假设。两套分配的分母不同。客户积分、服务收入和本地开发链排放分别记账。
- 买家要求若为及时响应，可以选首 token 这个指标。本例展示评测契约与评分实现错位的市场风险。未推断任一模型有意作弊。所有商业交易、独立客户和开放网络激励效果仍待验证。
