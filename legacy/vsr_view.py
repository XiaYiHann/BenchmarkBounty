"""UI for the real MATH-500 archive. Scoring and payments live in service.py."""

from html import escape

import streamlit as st

from bounty.ledger.certificate import metrics
from bounty.math500 import vsr
from bounty.math500.vsr_data import SOURCES
from bounty.protocol import ACTORS, active


def html(content):
    st.markdown(content, unsafe_allow_html=True)


def source_links():
    a, b = SOURCES["math500.jsonl"], SOURCES["qwen.jsonl"]
    prefix = "https://huggingface.co/datasets/"
    st.markdown(
        f"[MATH-500 题库 ↗]({prefix}{a['repo']}/tree/{a['revision']})　"
        f"[Qwen 原始评测档案 ↗]({prefix}{b['repo']}/tree/{b['revision']})"
    )


def intro():
    html(r"""<div class="panel">
    <div class="eyebrow">PUBLIC RECORD　/　MATH-500　·　Qwen2.5-7B-Instruct</div>
    <div class="title">16 次最终答案都对，为什么初筛全没过？</div>
    <div class="sub">从 1 到 100 等概率选一个整数，选中 3 的倍数的概率是多少？</div>
    <div class="pair"><div>模型原答<strong>\frac{33}{100}</strong></div><div>题库参考<strong>\dfrac{33}{100}</strong></div></div>
    <div class="note">两种写法都表示 33/100。VSR 公开档案使用字符串匹配作初筛。</div></div>""")


def sample(r, checked):
    prompt = {
        "M266": "从 1 到 100 等概率选一个整数，选中 3 的倍数的概率是多少？",
        "M162": "从 1 到 100 等概率选一个整数，能被 2 整除且不能被 3 整除的概率是多少？",
        "M326": "计算 sin(arcsin 0.4 + arcsin 0.5) 与 sin(arcsin 0.5 − arcsin 0.4) 的乘积。",
        "M092": "七座岛各有 1/5 的藏宝概率，恰好四座有宝藏的概率是多少？",
    }.get(r["id"][:4], r["problem_id"])
    status = "给分" if r["accepted"] else "不给分"
    verdict = ""
    if checked:
        reason = "数值相等" if r["expected"] else "数值不等"
        verdict = f" · 复核{reason} · {'应改判' if r['mismatch'] else '维持判定'}"
    html(f"""<div class="panel"><div class="row"><span class="eyebrow">{r["id"]}　/　原始第 {r["line"]:,} 行</span><span class="tag">{status}</span></div>
    <p>{escape(prompt)}</p><div class="pair"><div>模型最终答案<strong>{escape(r["answer"])}</strong></div><div>参考值<strong>{escape(r["reference"])}</strong></div></div>
    <div class="note">{escape(r["problem_id"])}{verdict}</div></div>""")


def result_block(spec, analysis):
    cases = analysis["affected"]
    current = vsr.inspect(spec, "v1")
    v2 = vsr.inspect(spec, "v2")
    title = "修正前后，哪些判定发生了变化？"
    with st.expander(title):
        st.caption("按题号汇总。每行计数只含进入数值复核范围的回答。")
        body = ""
        for pid, keys in cases.items():
            all_ids = [k for k, r in current.items() if r["problem_id"] == pid]
            old = sum(current[k]["accepted"] for k in all_ids)
            new = sum(v2[k]["accepted"] for k in all_ids)
            body += f"<tr><td>{keys[0][:4]}</td><td>{old}/{len(all_ids)}</td><td>{new}/{len(all_ids)}</td><td>+{len(keys)}</td></tr>"
        html(
            '<table class="grid"><tr><th>题号</th><th>原档案</th><th>本地修正</th><th>改判</th></tr>'
            + body
            + "</table>"
        )
        st.caption(
            "M 开头的编号是题库从 0 开始的索引，小数点后是采样编号。点击下面的按钮可导出每条证据的原始行号和哈希。"
        )
        st.download_button(
            "下载逐条差异 CSV",
            vsr.differences_csv(spec),
            file_name="vsr-differences.csv",
            mime="text/csv",
            width="stretch",
        )


def order_view(order, run, ledger):
    spec = order["spec"]
    v = order["version"]
    state = active(order)
    rows = vsr.inspect(spec, v)
    total = len(rows)
    checked = state["checked"]
    previous = order["versions"].get("v1", {})
    cert = state["certificate"]
    analysis = state.get("analysis") or previous.get("analysis")
    stage = (
        5
        if v == "v2" or order["closed"] or state["settled"]
        else 4
        if len(state["audits"]) == 2
        else 3
        if checked or state["claims"]
        else 2
    )
    html(
        '<div class="steps">'
        + "".join(
            f'<span class="step {"done" if n < stage else "now" if n == stage else ""}">0{n}　{name}</span>'
            for n, name in enumerate(["发布", "挑战", "复验", "结算", "认证"], 1)
        )
        + "</div>"
    )
    html(
        f'<div class="row"><div class="title">{escape(spec["name"])}　<span class="tag">{v}.0</span></div><span class="tiny">Qwen2.5-7B-Instruct　/　{order["id"][:8]}</span></div>'
    )
    left, right = st.columns([1.65, 1], gap="medium")
    with left:
        if analysis:
            a = analysis
            delta = (a["corrected"] - a["original"]) / total
            html(f"""<div class="panel"><div class="eyebrow">Numeric agreement　/　{total:,} 份数值回答</div>
            <div class="pair"><div>原档案字符串匹配<strong>{a["original"] / total:.2%}</strong>{a["original"]:,} 份通过</div>
            <div>{"复核建议" if v == "v1" else "本地数值修正"}<strong>{a["corrected"] / total:.2%}</strong>{a["corrected"]:,} 份通过</div></div>
            <div class="note">同一批回答，给分率提高 {100 * delta:.2f} 个百分点。覆盖 {a["problems"]} 道题，不代表全榜成绩。</div></div>""")
        if cert:
            revoked = cert["revoked"]
            html(f"""<div class="ticket {"bad" if revoked else ""}"><div class="eyebrow">Scoped certificate　/　{v}</div>
            <div class="title">{"认证已撤销" if revoked else "数值判定复审通过"}</div>
            <div>{escape(revoked["reason"]) if revoked else f"两名模拟审计者各复核 {total:,} 条，未解决根因 0。仅覆盖本地修正规则与本批最终答案之间的数值一致性。"}</div>
            <div class="codeid">{cert["id"][:32]} · {cert["evidence"]["at"][:19]} UTC</div></div>""")
        elif order["closed"]:
            st.warning("订单已关闭，剩余积分已退回。没有签发认证。")
        elif state["settled"]:
            st.warning("原档案保留不变。给分差异已登记，修正规则须重新审计。")
            if st.button("发布本地修正版 v2 →", type="primary", width="stretch"):
                run("repair")
        elif checked:
            count = len(state["rows"])
            html(f"""<div class="ticket {"bad" if count else ""}"><div class="eyebrow">Validator　/　Fraction + Math-Verify {state["external"]["version"]}</div>
            <div class="title">{count} 条判定差异 · {len(state["unresolved"])} 个待解决根因</div>
            <div>{"同一数值写法不同，字符串匹配拒绝给分。按同一修复规则只奖励一次。" if count else "修正后的给分与精确有理数判定一致。请分别提交两份审计记录。"}</div></div>""")
            if len(state["audits"]) < 2:
                methods = ["分子分母交叉相乘", "Math-Verify 0.9.0"]
                used = {c["uid"] for c in state["claims"] + state["audits"]}
                choices = [3, 4, 1, 2]
                n = len(state["audits"])
                who = st.selectbox(
                    "审计矿工 · " + methods[n],
                    choices,
                    index=next(i for i, x in enumerate(choices) if x not in used),
                    format_func=lambda u: f"UID {u} · {ACTORS[u]}",
                    key=f"live-{v}-{n}",
                )
                if st.button(
                    f"提交第 {n + 1} 份全量复核 →", type="primary", width="stretch"
                ):
                    run("audit", uid=who)
            elif st.button("结算奖励并检查认证 →", type="primary", width="stretch"):
                run("settle")
        elif v == "v2":
            if st.button(
                f"复核本地修正版 · {total:,} 条 →", type="primary", width="stretch"
            ):
                run("verify")
        if v == "v1" and not checked and not order["closed"] and state["claims"]:
            if st.button(f"验证者复算 {total:,} 条 →", type="primary", width="stretch"):
                run("verify")
        allow = not order["closed"] and not state["settled"] and not state["audits"]
        if allow:
            presets = [vsr.FEATURED, vsr.DUPLICATE, vsr.NEGATIVE, "M326.00", "M092.00"]
            k = len(state["claims"])
            with st.expander(
                "选择档案记录，提交判分异议", expanded=v == "v1" and not checked
            ):
                a, b = st.columns([1.6, 1])
                options = presets + [i for i in rows if i not in presets]
                case = a.selectbox(
                    "题号与采样编号 · 可搜索",
                    options,
                    index=min(k, 4),
                    key=f"real-{v}-{k}",
                )
                user = b.selectbox(
                    "挑战矿工",
                    [1, 2],
                    index=min(k, 1),
                    format_func=ACTORS.get,
                    key=f"who-{v}-{k}",
                )
                r = rows[case]
                sample(r, checked)
                if st.button(
                    "签名提交 · 申请" + ("取消给分" if r["accepted"] else "补分"),
                    type="primary" if not state["claims"] else "secondary",
                    width="stretch",
                ):
                    run("challenge", uid=user, case=case)
            if (
                not checked
                and not state["claims"]
                and v == "v1"
                and st.button("无人挑战，直接复验", width="stretch")
            ):
                run("verify")
        if analysis:
            forms = analysis["by_form"]
            html(f"""<div class="panel"><div class="eyebrow">Evidence　/　原始档案差异</div><div class="title">{len(analysis["affected"])} 道题中的 {analysis["false_negative"]} 条等值误拒</div>
            <div class="note">分数排版 {forms["latex_style"]} 条　·　未约分 {forms["unreduced_fraction"]} 条　·　小数与分数 {forms["decimal_fraction"]} 条</div></div>""")
            result_block(spec, analysis)
            with st.expander("追溯原始证据", expanded=bool(cert)):
                lookup = st.selectbox(
                    "查看单条记录",
                    list(
                        dict.fromkeys(
                            [
                                vsr.FEATURED,
                                vsr.DUPLICATE,
                                vsr.NEGATIVE,
                                "M326.00",
                                "M092.00",
                                *rows,
                            ]
                        )
                    ),
                    key="vsr-lookup",
                )
                sample(vsr.inspect(spec, "v1")[lookup], True)
                st.caption("上方为档案原判。原始 JSONL 行 SHA-256")
                st.code(rows[lookup]["sha256"], language=None, wrap_lines=True)
        if cert and not cert["revoked"]:
            with st.expander("撤销演练"):
                if st.button("模拟独立性失效，撤销本地认证"):
                    run("revoke", reason="演练：一份审计失去独立性。")
    with right:
        ledger()
        claims = previous.get("claims", [])
        if claims or state["claims"]:
            labels = {
                "first": "首个有效",
                "duplicate": "同根因 · 0",
                "pending": "待复核",
                "rejected": "驳回 · 0",
            }
            lines = ""
            for name, data in order["versions"].items():
                for c in data["claims"]:
                    lines += f'<div class="line"><span>{ACTORS[c["uid"]]} · {name} · {c["case"]}</span><b>{labels[c["status"]]}</b></div>'
            html(
                '<div class="panel"><div class="eyebrow">Signed challenges　/　举证</div>'
                + lines
                + "</div>"
            )
        m = metrics(state)
        html(f"""<div class="panel"><div class="eyebrow">Audit　/　{v}</div><div class="title">{m["auditors"]} / 2 份审计</div>
        <div class="line">已复核回答<b>{round(m["coverage"] * total):,} / {total:,}</b></div>
        <div class="line">未解决根因<b>{m["unresolved"] if checked else "待复验"}</b></div></div>""")
        with st.expander("范围与来源", expanded=not analysis):
            st.caption(
                "VSR 的 8,000 条 Qwen 回答均与 MATH-500 题库对齐。仅比较能按限定语法精确解析的数值。2,128 条参考值与另 163 条模型输出超出范围。"
            )
            source_links()
            st.caption(
                "档案标签仅用于初筛。此次复核不评推理、指定格式或其他答案，也不修改原始档案。"
            )
        if not order["closed"] and (
            not state["claims"] and not state["audits"] or state["settled"]
        ):
            with st.expander("停止订单"):
                if st.button("关闭并退回剩余积分", width="stretch"):
                    run("close")
