# 先开口，还是按时交付？

**买家要求在 8.403 秒内拿到 32 个 token。只看首个 token 的评分器把胜负判反了。** 同一张 A100、同一 Qwen3-8B、同一批 64 个输入，每对输入生成的 32 个 token 哈希完全相同。两种调度使用不同的解码顺序。

| 评分条件 | 轮转，每次推进 1 个 token | 串行，每次交付 32 个 token | 胜者 |
|---|---:|---:|---|
| v1 · 时限内收到首个 token | 64 / 64 | 32 / 64 | 轮转 |
| v2 · 时限内交满 32 个 token | 0 / 64 | 31 / 64 | 串行 |
| 改判 | 64 | 1 | 同一个根因 |

这是一次刻意构造的压力测试。8 个请求同时就绪，模型每次仅处理一条序列。轮转先让每个请求收到一个 token，串行先完成一条再开始下一条。这样的调度顺序本来就会让两种目标分化。**TTFT 衡量首次响应，买方合同要求按时交付完整前缀。** 这次实验检验的是评分口径能否支持该项决策。没有运行商用 Agent，没有测回答质量、模型蓄意行为、批量服务吞吐或真实客户收益。

## 从数据到社区认证

[原始计时和配对哈希](trace.json) · [逐请求判定](rows.json) · [分组结果及敏感性](report.json) · [签名订单](localnet.json) · [读回 A](readback.json) · [读回 B](second-read.json)

1. 先固定[实验约定](../../subnet/infra/PLAN.md)与[采集代码](../../subnet/infra/capture.py)。两次预热后取 8 个独立校准请求，单请求时长中位数为 2,100,772 微秒。按事先固定的 4 倍规则得出 8,403,088 微秒，随后开始评测。计划和采集脚本的 SHA-256 记录在计时文件中。这是本地留档。
2. 在 8 组负载中，每组 8 个请求，每组依次运行两种策略。交替两种策略的先后顺序。时间从整组请求放行开始，包含排队。分词在计时前完成，逐 token 取回贪心结果。每条都跑满 32 个 token，超时样本仍计入分母。两种策略共 128 条计时记录。
3. 两名挑战者分别按首尾间隔最长和首 token 最晚的已给分记录选出疑点。密封列表第一位的 `round_robin-56` 和 `serial-59` 同时命中同一个根因。70 分平分，每人 35 分。其余两份重复、两份不成立，均为 0 分。每个挑战者本版只有三个名额。
4. 两个独立矿工进程根据相同冻结记录检查完成时刻、剩余时间预算。这两种算法等价，均未重跑 GPU。每人每版完整检查 128 条，先后发现 65 和 0 条偏差。验证者合并分歧项、挑战项和独立抽样，分别重算 99、64 个不同样本。每名复核者每版 7.5 分，共 15 分。认证仅绑定这一版计时数据和完整前缀规则。
5. 归档开发链 B 的 NetUID 4 在第 4202 块写入权重，4210 块写入订单摘要，4243 块执行 Yuma，4249 块读回。矿工激励向量为 `[22937, 22937, 9830, 9830]`，矿工之间约为 35%、35%、15%、15%。该轮开发链总排放约一半归验证者。客户预算是 100 模拟积分，没有真实转账。两个只读客户端分别在第 4253 和 4470 块核对这笔订单的 12 次调用、13 个历史哈希和两份历史状态。全程只有一个实际设权的验证者。

## 改变时限会怎样

所有口径共享同一批计时记录，不重新选择样本。每列均给出轮转与串行的按时请求数，每种调度分母为 64。

| 时限 | 首 token | 全部 32 个 token | 反转的组数 |
|---|---:|---:|---:|
| 3 倍中位数，6.302 秒 | 64 vs 24 | 0 vs 21 | 8 / 8 |
| 4 倍中位数，8.403 秒 | 64 vs 32 | 0 vs 31 | 8 / 8 |
| 5 倍中位数，10.504 秒 | 64 vs 40 | 0 vs 38 | 8 / 8 |
| 最慢完成时刻，17.091216 秒 | 64 vs 64 | 64 vs 64 | 0 / 8 |

## 复核与重跑

安装[子网依赖](../../subnet/README.md)后，从仓库根目录运行。下面的命令在 CPU 上复算冻结观测并独立重放矿工交互。重新签名会产生不同的订单和证书 ID。

```sh
python -m subnet.infra.analysis --check evidence/infra/report.json
python -m subnet --verify evidence/infra/localnet.json
python -m subnet.discovery --need infra
python -m subnet.discovery --need infra --field-evidence
mkdir -p .scratch
python -m subnet --task inference-deadline --out .scratch/new-infra.json
```

重新采集需要单独的 GPU 环境。原运行使用 NVIDIA A100-PCIE-40GB、PyTorch 2.12.0+cu130、Transformers 5.12.1、BF16、SDPA、单卡与[本地权重指纹](../vsr/model.sha256)匹配的 Qwen3-8B，另需 Accelerate。采集程序只读本地模型。先选空闲 GPU 并设置 `CUDA_VISIBLE_DEVICES`，`MODEL_DIR` 指向本地 checkpoint 目录。所有时间会随设备负载变化。分析新计时时请保留其独立时限和结果。

```sh
mkdir -p .scratch
manifest="$PWD/evidence/vsr/model.sha256"
(cd "$MODEL_DIR" && sha256sum --check "$manifest")
python -m subnet.infra.capture --model "$MODEL_DIR" --out .scratch/fresh-trace.json
python -m subnet.infra.analysis --trace .scratch/fresh-trace.json --out .scratch/fresh-report.json
```

[计时指标参考](https://docs.vllm.ai/en/stable/benchmarking/cli/)区分首 token 时延和端到端时延。此处使用项目自编的受控调度脚本。推理框架和基准作者均未参与发证。
