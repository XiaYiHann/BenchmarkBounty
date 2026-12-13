# Benchmark Bounty · 现场路演

**Trusted Evaluation for Everyone.** · EthanXIA · Track 1 · Build a Subnet

[七页 PDF](Benchmark-Bounty-Track1.pdf) · [60 秒视频](../promo/Benchmark-Bounty.mp4) · [现场演示](../evidence/demo/README.md) · [中文提案](../PROPOSAL.md) · [交互版构建](remotion/README.md)

七页共 210 秒。完整视频可单独播放，计时表未额外预留视频时间。

## 01　0:00–0:15　Trusted Evaluation for Everyone

假设我开发了一个 AI Infra Agent，想把它作为服务出售。买家凭什么相信它比其他方案更好？

## 02　0:15–0:55　When Benchmarks Fail

我们在一张 A100 上让同一个模型处理同一批请求。买家要在 8.403 秒内收到 32 个 token。只看首个 token，轮转以 64 比 32 胜出。看完整交付，轮转是 0，串行是 31。相同模型、相同输出，换了评分规则，买家就会选另一家。128 条判定里有 65 条改变，指向同一个评分问题。

## 03　0:55–1:20　Infinite Needs, Diverse Benchmarks

写代码、做研究、控制机器人，需要衡量的能力各不相同。每个领域都可以建立自己的评测。可是，谁来评测这些评测？Who benchmarks the benchmarks?

## 04　1:20–1:55　Benchmark Integrity Subnet

创建者公布评测契约、版本和悬赏。两名挑战矿工提出反例，另两名矿工完整复核。验证者重算争议、合并重复报告。修复后的版本要重新审计，通过后才能拿到绑定证据的证书。证书可以撤销，历史账本保留。

## 05　1:55–2:30　Reward Verified Contributions

双版本订单预留 100 个模拟积分。70 分奖励有效根因，30 分支付两轮完整复核。挑战者先承诺再公开，同一根因只付一次，同版本禁止自审。发现问题和确认修复都能拿到审计费。客户付费也可能被拒证。

## 06　2:30–3:05　Working MVP

在准备好的项目根目录运行 `.venv/bin/python -m subnet.demo`。需要只读回放时加 `--replay`。

现场由 4 名矿工和 1 名验证者新签 Infra 订单并复审数学版本。历史数学初审覆盖 5,709 份公开回答，限定数值范围内的已知差异从 84 降到 0。幻灯片表内为三笔独立任务。终端历史区的 NetUID 8 是另一笔合并结算，Yuma 在第 9457 块执行。

## 07　3:05–3:30　The Benchmark Economy

三类评测共计费 11 次，模拟收入 110 分。发布者获得 88 分，数学复审花费 1.5 分，储备还剩 20.5 分。我们希望评测收入能反哺审计，让每一种智能需求都有值得信任的评测标准。

**Benchmark Bounty. Trusted Evaluation for Everyone.**

## 复核入口

[模拟资金与链上权重](../evidence/economy/README.md) · [撤销与退款](../evidence/settlement/README.md) · [新请求对照](../evidence/utility/README.md)

第六页 132 项测试为制稿时的快照。当前测试可按[项目首页](../README.md)的命令复跑。所有实验角色由一个团队运行，客户需求与真实收入仍待验证。
