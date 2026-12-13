# Benchmark Bounty

**Trusted Evaluation for Everyone.**

**Who benchmarks the benchmarks?** · 让每个人都能获得值得信任的评测标准

Anyone can build a benchmark. Anyone can challenge a benchmark. Anyone can prove their AI's capabilities. Anyone can find the right AI for their needs.

**Bittensor 赛道一 · Build a Subnet · 数据与模型评估** · **EthanXIA**

## 1. 引言：把可信评测商品化

**Lium 将算力商品化，Chutes 将推理商品化，Affine 将模型改进商品化；Benchmark Bounty 希望将可信评测能力（Benchmark Integrity）商品化。**

AI 需求天然呈长尾分布——AI Infra 工程师关注推理与调度，程序员关注代码与软件工程，科研人员关注实验推理，制造企业关注机器人控制，AI Agent 关注工具调用与模型选型。不存在一个超级 Benchmark 能衡量所有智能；但如果评测本身有缺陷（无论是外部公开研究记录的 Reward Hacking 与题目噪声，还是评分器指标偏差），优秀 AI 就无法证明自身价值。

我们通过两组可离线复算的真实实验验证评分口径如何直接改写结论（均衡量评分严谨性，不指控模型蓄意作弊）：

1. **AI Infra 实测（`inference-deadline`，「先开口，还是按时交付？」）**：同一张 NVIDIA A100、同一 Qwen3-8B、同一批 64 个输入（每对 32-token 哈希 100% 相同），买方合同要求在 `8.403 秒`（4× 单请求中位数 `2.101 秒`）内交付完整 32 token。仅看首 token 时延（v1）判轮转 `64/64` 胜串行 `32/64`；改为完整 32 token 交付（v2）后，轮转 `0/64`、串行 `31/64`，**8/8 负载组胜负全部反转**（共 65 条改判归并 1 根因，3×/4×/5× 三档均 8/8 反转，最慢完成时刻 `17.091 秒` 上界对照回归 0/8；见 [evidence/infra/README.md](evidence/infra/README.md)）。
2. **MATH-500 公开档案实测（`vsr-math500`）**：Qwen2.5-7B-Instruct 在 `M266` 题 16 次回答均为 `\frac{33}{100}`，参考答案仅多一个排版字母 `d`（`\dfrac{33}{100}`），字符串初筛给 `0/16`，精确数值复核给 `16/16`。全部 8,000 条中 5,709 条可精确核对（367 题），给分率由 `77.28%`（4,412）升至 `78.75%`（4,496），[84 条差异](evidence/vsr/differences.csv)集中于 9 题（排版 50、小数分数 23、未约分 11，均见 [derivations.json](evidence/vsr/derivations.json)）。

## 2. 激励与机制：继承 Lium · Affine · Vanta 的去重悬赏

Benchmark Bounty 聚焦两层竞争中的第二层（**AI 在 Benchmark 上竞争，Benchmark 在可信度与实际价值上竞争**），并吸收 Bittensor 头部子网的三项成熟基因：
- **Lium（开放市场）**：任何人可提供与消费评测，参考其按次收费与矿工分成逻辑（Lium 公开算力提供者分得 95% 租赁费）。
- **Affine（累积式改进母体）**：`Model v1 → 改进 → 验证 → Model v2` 对应 **`Benchmark v1 → Miner 发现缺陷 → Validator 独立复现 → 修复重审 → Benchmark v2`**。
- **Vanta（能力证明）**：统一规则下证明真实智能能力并赢得市场回报。

在单笔审计订单层（100 模拟积分，按百分之一整数记账），70 积分奖励新发现的可复现根因，30 积分支付两轮独立全量复核（两名复核者每版各 7.5、两版共 15，查错与通过同价）：

| 角色 / 贡献 | MATH-500（单根因首发现） | AI Infra（同位命中）/ Retrieval（双根因） | 核心约束 |
|---|---:|---:|---|
| 挑战矿工 1 (Nova) | 70 | 35 | 同根因不重奖，同位/双根因平分 |
| 挑战矿工 2 (Atlas) | 0 | 35 | 重复与无效申诉均为 0，防刷量 |
| 独立复核者 1 (Iris) | 15 | 15 | v1 7.5 + v2 7.5，同版禁自审 |
| 独立复核者 2 (Orion) | 15 | 15 | 双路分歧即冻结，无挑战退还 70 |

**双账本严格分离**：买方 100 模拟积分与开发链 Yuma 排放独立记账。单验证者本地开发链中，验证者占总排放约 50%，矿工侧 Incentive 与 Emission 归一后精准对齐 `70/0/15/15` 或 `35/35/15/15`。70/30 为首版演示参数，尚无博弈均衡证明。

## 3. 贡献者（矿工）：挑战与复核双角色竞争

子网以 4 个独立 OS HTTP 进程实现两类矿工角色（[subnet/transport.py](subnet/transport.py)，Bittensor v11 双向签名）：
- **挑战矿工**：读取冻结快照与契约，在**挑战证据层先交哈希承诺，收齐签名后带盐揭示**（抑制抄答案与抢跑）。每人每版限 3 条，无效项消耗配额得 0 分，掉线得 0 分。
- **审计矿工**：两名独立身份使用不同实现（如整数交叉相乘 vs Math-Verify 0.9.0；或两种独立计时校验逻辑）提交 100% 覆盖判定与摘要。同版挑战者严禁自审；任一复核缺席或双路分歧即冻结整轮。

需说明：现阶段本机独立进程与 SR25519 密钥验证协议隔离，尚未解决现实世界女巫攻击与自然人独立性。

## 4. 评估者（验证者）：签名核验、O(k) 抽检与量化发证

验证者核验全部双向 SR25519 签名与承诺哈希，并对争议/挑战样本叠加独立随机抽检重算（`vsr-math500` 复算 151/64 条；`inference-deadline` 复算 99/64 条，同时双审每版全覆 5,709 / 128 条）。仅当满足四条量化门槛——**100% 约定范围覆盖、2/2 独立审计一致、0 未解决根因、v2 从零复审不继承旧版**——才签发绑定数据哈希与评分规则的可撤销社区凭证。

在与 MATH-500 题面完全去重的 256 道分数题上用 A100 独立运行 Qwen3-8B（[experiment/METHODS.md](experiment/METHODS.md)），排除 77 条达长度上限与 3 条超语法后，剩余 176 条中字符串通过 149 → 统一排版 163（+14）→ 精确数值 165（+2），共改判 16 条，双审 0 分歧（[answers.json](evidence/vsr/answers.json)、[holdout.json](evidence/vsr/holdout.json)）。

## 5. 市场定位、头部子网对标与经济闭环

在 AI 五层产业栈中——`Compute (Lium · Targon) → Training (Affine) → Inference (Chutes · Engy) → Evaluation (Benchmark 生态) → Evaluation Integrity (Benchmark Bounty)`——我们定位于**服务其他子网与 AI 市场的评测信任层**。以下依据 2026-12-13 Taostats 市值快照（市值不等于商业收入或盈利能力）与公开资料对标：

| 子网 / 项目 | Taostats 市值快照 | 核心商品 | 商业模式参考 | 对我们的借鉴 |
|---|---:|---|---|---|
| Lium · SN51 | 547.82K TAO | GPU Compute | 按算力时长收费（矿工分 95%） | 开放市场商业化参考 |
| Chutes · SN64 | 377.15K TAO | Inference | 按 Token / 部署时长计费 | 按次调用商品化参考 |
| Targon · SN4 | 316.85K TAO | Confidential Compute | 安全 GPU / VM 租赁 | 可验证基础设施口径 |
| Vanta · SN8 | 213.75K TAO | Trading Performance | 注册费等网络业务收入 | 统一规则能力证明 |
| Engy · SN53 | 194.55K TAO | Verified Inference | 推理 API 收费 | 可信推理评测需求方 |
| Affine · SN120 | 182.26K TAO | Model Improvement | 增量改进网络激励 | 累积式增量改进母体 |
| **Benchmark Bounty** | 尚未注册子网 | **Benchmark Integrity** | 审计悬赏 + 按次评测服务（MVP） | 评测资产复用与服务全生态 |

**稀缺矿工资源分配与价值框架**：为防止泛滥刷无价值榜单，长期网络价值须同时满足真实需求、可信度与实际效用：

$$\text{Economic Value} \propto D_{\text{真实需求}} \times I_{\text{可信程度}} \times U_{\text{实际评测效用}}$$

（此为价值分析框架，非当前已实现奖励公式。买方审计费与“是否通过”严格脱钩。）当前 MVP 已跑通 **Integrity（I）**；1,000 次排列 `K=12` 对照显示轮转覆盖 `5.85` 题、仅排版 `3.55` 题、随机 `0.76` 题、全量扫描基准 `5.91` 题（筛选成本不同，不宣称去中心化已优于全扫）。真实需求（D）、业务效用（U）与付费闭环需由下一阶段外部试点验证。

## 6. 系统架构与可复现验证

```mermaid
flowchart LR
    Sub[其他子网与长尾需求<br/>Infra · Math · Retrieval · Coding · Agent] --> Pub[发布者锁定契约与预算]
    Pub --> Chal[挑战矿工 ×2<br/>独立 HTTP · 证据层承诺-揭示]
    Pub --> Ver[审计矿工 ×2<br/>独立实现 · 100% 全量复核]
    Chal --> Val[验证者<br/>v11 双向验签 · O(k) 抽检 · 根因归并]
    Ver --> Val
    Val --> Chain[本地 Subtensor 开发链<br/>set_weights + BLAKE2b 摘要 → Yuma]
    Val --> Cert[限定范围可撤销社区凭证]
    Cert --> Disc[评测广场与发现目录<br/>Integrity 与 Utility 边界明示]
```

已核验的三类跨领域本地开发链实证（一键离线验签）：

| 任务与证据文件 | 样本与根因 | 本地开发链与关键区块 | 矿工激励归一 |
|---|---|---|---|
| `inference-deadline` · [evidence/infra/localnet.json](evidence/infra/localnet.json) | A100 128 签核行 · 65→0 差异（1 根因并列） | 归档链 B NetUID 4 · `#4202` 设权 · `#4210` 摘要 · `#4243` Yuma | `35% / 35% / 15% / 15%` |
| `vsr-math500` · [evidence/subnet/localnet.json](evidence/subnet/localnet.json) | VSR 5,709 行 · 84→0 差异（1 根因） | 开发链 A NetUID 6（另有链 B NetUID 2 复跑）· `#4670` 设权 · `#4704` Yuma | `70% / 0% / 15% / 15%` |
| `retrieval-at-2` · [evidence/subnet/archive/retrieval.json](evidence/subnet/archive/retrieval.json) | 8 行合成检索 · 4→0 差异（2 独立根因） | 归档链 B NetUID 3 · `#710` 设权 · `#718` 承诺 · `#752` Yuma | `35% / 35% / 15% / 15%` |

```sh
.venv/bin/python -m subnet --verify evidence/infra/localnet.json
.venv/bin/python -m subnet --verify evidence/subnet/localnet.json
.venv/bin/python -m subnet --verify evidence/subnet/archive/retrieval.json
.venv/bin/python -m subnet.api --check
```

**边界披露**：开发链为本机 single authority 回环节点（Bittensor 11.3.11），不连接 Finney/测试网/主网，不含真实 TAO；开发链直接提交权重（`CommitRevealWeightsEnabled: false`），承诺-揭示位于挑战证据层；矿工端口通过本机管道引导；未穷举生态，不主张为唯一评测质量保障项目。
