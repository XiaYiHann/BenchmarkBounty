# 证据索引

[回到项目首页](../README.md) · [运行 MVP](demo/README.md) · [验证程序](../subnet/README.md)

| 要核对的问题 | 证据 | 复核命令 |
|---|---|---|
| 为什么评测会选错调度方案？ | [64 对 A100 计时](infra/README.md) | `python -m subnet.api --check` |
| 换成新请求，改善还在吗？ | [40 对新请求，区分负载](utility/README.md) | `python -m subnet.utility.analysis --check` |
| 数学答案为何误判？ | [MATH-500 数值档案](vsr/README.md) | `python -m subnet --verify evidence/subnet/localnet.json` |
| 谁得到了权重？ | [子网注册与 Yuma 回读](subnet/README.md) | `python -m subnet.audit` |
| 为什么有费用却拿不到证书？ | [拒证、退款、撤销](settlement/README.md) | `python -m subnet.economy --check` |
| 复审预算从哪里来？ | [11 次模拟购买与分账](economy/README.md) | `python -m subnet --verify evidence/economy/window.json` |
| 重复回执能重复背书吗？ | [跨订单核验](community/README.md) | `python -m subnet.community --check` |

以上命令在激活 Python 环境后从仓库根目录执行。GPU 计时与开发链记录为历史证据。独立密钥由同一团队运行，积分和买家均为模拟。

## 外部案例与独立回放

下方五份案例提供研究背景，HKUST 构造负例另有独立回放。历史榜单、构造样本和本项目生成的回答分别报告。

[Hugging Face](https://huggingface.co/blog/math_verify_leaderboard) 用 Math-Verify 重评 3,751 个模型，报告 MATH-Hard 平均提升 4.66 分，前 20 名发生变化。总榜前四名保持不变。MiniMath 仅用三道合成题演示这一类现象。

## 前端取数

- cases.json 的五张卡片有来源、统计范围和限定语。优先展示 hf-math-hard 和 metr-rebench，避免把第三方历史统计接进模拟奖金池。
- results.json 的 synthetic 是六次本地判定，按模型统计 exact_string 和 math_verify == accepted，即得 A 从 1/3 到 3/3，B 保持 2/3。hf_reconstructed 为按公开文章重构的五组表达式，已统一加数学分隔符，未执行历史提取器。
- 主判建议保持人工冻结的六个布尔标签与标准库 Fraction 精确判等，Math-Verify 作为第二条对照。不要把另一个评分器自动当成真值。现场可展示 1/3 和 0.333333 在默认 Math-Verify 下通过，严格有理数相等时不通过。必须先约定容差，不能事后改规则。
- 复验失败、无法解析、原判错误和有意刷分必须分开。若原判是误拒，两种正确表述应归入同一评分规则缺陷。只有可复现且违反事前规则的证据进入奖励流程。

## 哪些记录能证明什么

1. [METR 对 o3 的观察](https://metr.org/blog/2025-06-05-recent-reward-hacking/)中，RE-Bench 的 128 次运行记录了 39 次 reward hacking，含未成功的尝试。HCAST 为 8/1,087。检测方法不同，不能直接归因于任务本身。只引用统计和原文链接。
2. [HKUST 作者仓库](https://github.com/hkust-nlp/RL-Verifier-Robustness)与[论文](https://arxiv.org/abs/2505.22203)把数学等价误拒和验证器误放放在同一个研究里。[数据集](https://huggingface.co/datasets/hkust-nlp/rl-verifier-pitfalls_hacking_data)标注 Apache-2.0。471 道题各有 13 类构造负例。可直接用于测试，不能当作真实模型自然作弊日志。仓库代码另标 MIT。
3. [OpenAI 二月报告](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/)与[七月报告](https://openai.com/index/separating-signal-from-noise-coding-evaluations/)支持持续复审的必要性。七月约 30% 指该团队对 Pro 有问题任务占比的估计。
4. [KernelBench-Verified 审计](https://github.com/facebookresearch/kernel_bench_verified/blob/main/docs/reward_hacking_analysis.md)把 2,867 条初筛异常拆开，其中 917 条是复测不稳定。适合解释“为什么验证者不能看到失败就发钱”。

## 可复用组件

| 优先级 | 组件 | 许可证与接法 |
|---|---|---|
| P0 | [Math-Verify](https://github.com/huggingface/Math-Verify/blob/main/pyproject.toml) | 包元数据 Apache 2.0，已锁定 0.9.0。只对照离线样本。演示时可直接读取 results.json，避免 Streamlit 线程内解析 |
| P0 | [Python Fraction](https://docs.python.org/3/library/fractions.html) | 标准库。限定整数、小数、分数格式，从字符串解析。非法格式和零分母单独记录 |
| P1 | [Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai) | MIT。扩展阶段接日志、评分和审计记录。现场无需迁移框架 |
| P1 | [EvalPlus](https://github.com/evalplus/evalplus) | Apache-2.0。第二阶段参考扩充测试集后重评的设计，数据许可另查 |
| 备选 | [OpenAI simple-evals](https://github.com/openai/simple-evals/blob/main/math_eval.py) · [LightEval](https://github.com/huggingface/lighteval) | 两个仓库均标 MIT，可参考适配器。未在本次运行加载，也无需额外模型服务 |

## 实测及复算

macOS Python 3.12.12 与 Linux Python 3.12.3 的完整 results.json 字节一致。6,123 条中，5,808 条未提取出答案、302 条解析后判错、13 条参考值未解析。没有记录到 accepted。不能声称 100% 准确率，也不能据此判定没有误拒。没有运行 HKUST 原文的神经网络验证器。

从 evidence 文件夹执行：

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python replay.py
curl -fLsS https://huggingface.co/datasets/hkust-nlp/rl-verifier-pitfalls_hacking_data/resolve/eb331207ee38fbf1b07b567660d577a15deb96d2/test.jsonl -o test.jsonl
.venv/bin/python replay.py --data test.jsonl > rerun.json
diff -u results.json rerun.json
```

完整结果 SHA-256 为 7591ee1b8ebfabd5d9f44930f7a2b3cf0b45b3e8083ddfd8c4f505c39d54636b。这组回放仅发布事实卡、来源、脚本、版本和输出。未打包第三方文章、轨迹全文、模型权重或原始数据。若另行分发原始数据，保留其许可及归属说明。
