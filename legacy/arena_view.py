"""Use the same ledger for free choice of local challenger strategies."""

import json
import subprocess

import streamlit as st

from bounty.orders import competition
from bounty.protocol import ROOT

ART = ROOT / "evidence/vsr"
NAMES = {
    "random": "随机抽样",
    "latex_style": "分数排版",
    "decimal_fraction": "小数与分数",
    "unreduced_fraction": "未约分分数",
    "round_robin": "三种策略轮转",
    "exact_scan": "集中式全量核对",
}


def show(db, switch, html):
    with st.expander("现场对战　/　由两名矿工自动挑选证据"):
        st.markdown(
            "**从 1,297 条初筛未通过的数值回答中，各选 3 条。** 每人轮流签名，首个有效根因获 70 积分。两位复核者各得 15。若无人命中，退回 70。"
        )
        a, b, c = st.columns([2, 2, 1])
        left = a.selectbox(
            "Nova 的策略", competition.MINERS, index=0, format_func=NAMES.get
        )
        right = b.selectbox(
            "Atlas 的策略", competition.MINERS, index=4, format_func=NAMES.get
        )
        seed = c.number_input("种子", 0, 999, 0, 1)
        turns = competition.proposals(left, right, seed)
        st.caption(
            "偶数种子 Nova 先交，奇数种子 Atlas 先交。两人使用相同的随机顺序，按各自策略优先选题。"
        )
        st.code(
            "  →  ".join(
                ("Nova" if uid == 1 else "Atlas") + " " + case for uid, case in turns
            ),
            language=None,
            wrap_lines=True,
        )
        if st.button("运行这场对战 · 100 积分", type="primary", width="stretch"):
            try:
                with st.spinner("矿工逐条签名，验证者复算，两个版本分别审计并结算…"):
                    order = competition.compete(db, left, right, seed)
                switch(order["id"])
            except (ValueError, subprocess.SubprocessError) as e:
                st.error(str(e))
    with st.expander("实验结果　/　同样的提交次数，哪种策略覆盖更多题？"):
        samples = {"Qwen2.5-7B · VSR 归档": "archive"}
        if (ART / "holdout.json").is_file():
            samples["Qwen3-8B · 新生成"] = "holdout"
        a, b = st.columns([2, 1])
        source = a.selectbox("评测数据", list(samples))
        k = b.radio("每轮候选名额", [6, 12, 24], horizontal=True, index=1)
        tag = samples[source]
        s = json.loads((ART / (tag + ".json")).read_text())
        comparison = s["comparison"]
        budget = comparison["by_budget"][str(k)]
        if tag == "holdout":
            st.caption(
                "从 MATH 测试集中排除与 MATH-500 同题面的题，再定向抽取 256 道分数题。每题重新生成一次，实验仅比较本地评分。"
            )
            st.caption(
                "　·　".join(
                    f"{label} {s['status'].get(key, 0)}"
                    for key, label in (
                        ("confirmed", "纳入"),
                        ("limit", "达到生成上限"),
                        ("missing_box", "未提取到最终答案"),
                        ("unsupported", "超出语法"),
                        ("disputed", "复核分歧"),
                    )
                )
            )
        else:
            st.caption(
                "原作者用字符串作初筛。这里评估同一批回答在精确数值政策下的差异，未调整官方榜单。"
            )
        n = s["denominator"]
        score = s["score"]
        st.markdown(
            f"在 **{n:,}** 条可判定记录中，字符串匹配通过 **{score['lexical']:,}** 条，仅统一 LaTeX 分数命令通过 **{score['styled']:,}** 条，精确数值等价通过 **{score['exact']:,}** 条。"
        )
        body = ""
        for method, stats in budget["means"].items():
            body += (
                f"<tr><td>{NAMES[method]}</td><td>{stats['rows']:.2f}</td><td>{stats['questions']:.2f}</td>"
                f"<td>{stats['forms']:.2f}</td><td>{stats['root_found']:.1%}</td></tr>"
            )
        html(
            '<table class="grid experiment"><tr><th>策略</th><th>确认条数</th><th>涉及题数</th><th>写法数</th><th>发现根因</th></tr>'
            + body
            + "</table>"
        )
        st.caption(
            f"从 {comparison['candidates']:,} 条初筛未通过的回答中各选 {budget['submitted']} 条。取相同的 1,000 种顺序求平均。轮转依次检查三类写法，集中式基准提前核对全部候选。提交名额相同，筛选成本不同。"
        )
        st.caption(
            "对照只衡量候选筛选。相同根因只奖励一次，重复抽样不产生额外积分。完整订单仍需全量复核。"
        )
        st.download_button(
            "下载完整对照数据",
            (ART / (tag + ".json")).read_bytes(),
            file_name=tag + ".json",
            mime="application/json",
        )
