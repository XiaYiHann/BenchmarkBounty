"""Streamlit desk for the local Benchmark Bounty demonstration."""

import json
import subprocess
from html import escape

import streamlit as st

from bounty.audit.validator import evaluate
from bounty.ledger.certificate import metrics
from bounty.ledger.rewards import balance, weights
from bounty.ledger.service import Store, report
from bounty.math500 import vsr
from bounty.orders.vsr_trial import execute
from bounty.protocol import ACTORS, ROOT, active
from legacy import arena_view, vsr_view

st.set_page_config(
    page_title="Benchmark Bounty",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="collapsed",
)
db = Store()
cases = json.loads((ROOT / "evidence/cases.json").read_text())
external = json.loads((ROOT / "evidence/results.json").read_text())


def html(content):
    st.markdown(content, unsafe_allow_html=True)


def pts(amount):
    return f"{amount / 100:,.2f}".rstrip("0").rstrip(".")


def btn(text, **kwargs):
    return st.button(text, width="stretch", **kwargs)


def panel(title, content, caption=""):
    html(
        f'<div class="panel"><div class="eyebrow">{caption}</div><div class="title">{title}</div>{content}</div>'
    )


def row(label, value):
    return f'<div class="line"><span>{label}</span><b>{value}</b></div>'


def switch(oid=None):
    if oid:
        st.query_params["order"] = oid
    else:
        st.query_params.clear()
    st.rerun()


html("<style>" + (ROOT / "legacy" / "style.css").read_text() + "</style>")
html(
    '<div class="brand"><div><span class="logo">B²</span>Benchmark Bounty</div><span class="tag">BITTENSOR　/　LOCAL SIM</span></div>'
)
order = db.read(st.query_params.get("order", ""))


def run(action, **args):
    try:
        db.update(order["id"], order["revision"], action, **args)
    except (ValueError, subprocess.SubprocessError) as e:
        st.error(str(e))
        return
    st.rerun()


def scores(version):
    rows = evaluate(order["spec"], version)
    totals = {
        m: sum(r["accepted"] for r in rows.values() if r["model"] == m) for m in "AB"
    }
    result = ""
    for m, n in totals.items():
        win = n == max(totals.values())
        result += f'<div class="row"><b>Model {m}</b><span class="score">{100 * n / 3:.1f}%</span></div><div class="rule {"" if win else "weak"}"><div style="width:{100 * n / 3}%"></div></div>'
    return result


def grid(v):
    rows = evaluate(order["spec"], v)

    def value(key):
        r = rows[key]
        return f'<span class="{"hit" if r["accepted"] else "miss"}">{escape(r["answer"])} {"✓" if r["accepted"] else "×"}</span>'

    htmlrows = "".join(
        f"<tr><td>{q['prompt']}</td><td>{q['gold']}</td><td>{value(q['id'] + 'A')}</td><td>{value(q['id'] + 'B')}</td></tr>"
        for q in order["spec"]["items"]
    )
    return (
        '<table class="grid"><tr><th>题目</th><th>参考值</th><th>Model A</th><th>Model B</th></tr>'
        + htmlrows
        + "</table>"
    )


def ledger():
    paid = sum(t["amount"] for t in order["ledger"] if t["kind"] != "refund")
    budget = order["spec"]["budget"]
    details = (
        row("已发奖励", pts(paid))
        + row("待结算", pts(balance(order)))
        + row("退回发布者", pts(budget - paid - balance(order)))
    )
    panel(pts(budget) + " 模拟积分", details, "Escrow　/　70% 发现 · 30% 审计")
    with st.expander("逐笔流水与矿工权重", expanded=order["closed"]):
        if not order["ledger"]:
            st.caption("首个有效根因获 70%。每名审计者每版获 7.5%，余额在关闭时退回。")
        for t in order["ledger"]:
            st.text(
                f"{t['version']} · {ACTORS.get(t['uid'], 'Publisher')} · {t['kind']}  +{pts(t['amount'])}"
            )
        w = weights(order)
        if w:
            st.caption("本地建议权重 · 已发奖励归一化")
            html(
                "".join(
                    row(f"UID {u} · {ACTORS[int(u)]}", f"{val:.1%}")
                    for u, val in w.items()
                )
            )


def records():
    with st.expander("研究证据库　/　5 份公开记录"):
        st.caption(
            "下方是第三方报告与离线复算。MATH-500 使用公开模型回答，MiniMath 使用合成回答。"
        )
        for c in cases:
            st.markdown(f"**[{c['title']}]({c['source']})**")
            st.caption(c["scope"] + " " + c["boundary"])
            st.json(c["metrics"], expanded=True)
        st.write("HKUST 负例回放 · 共 6,123 条，未包含正例")
        st.json(external["hkust"]["results"])
        st.caption("无法解析不等于正确拒绝。此回放不能用于宣称 100% 准确率。")


if not order:
    mode = st.radio(
        "选择工作台",
        ["MATH-500 · 真实档案", "MiniMath · 合成演示"],
        horizontal=True,
        label_visibility="collapsed",
    )
    is_real = mode.startswith("MATH-500")
    left, right = st.columns([1.35, 1], gap="large")
    with left:
        html(
            '<div class="hero"><div class="eyebrow">Proof of Benchmark Integrity　/　01</div><div class="headline">Who benchmarks<br>the <b>benchmarks?</b></div><div class="sub">用悬赏找出可复现的评分偏差。修复后重新审计，每笔奖励都有据可查。</div></div>'
        )
        if is_real:
            vsr_view.intro()
        else:
            panel(
                "3,751 个模型被重新评分",
                '<p class="sub">Hugging Face 更换数学评分器后，MATH-Hard 平均成绩上升 4.66 分，前 20 名重新洗牌。总榜前四名保持不变。</p><a href="'
                + cases[0]["source"]
                + '" target="_blank">查看原始报告 ↗</a>',
                "Case 01　/　Hugging Face · 2025",
            )
    with right:
        with st.form("publish"):
            html(
                '<div class="eyebrow">Publish　/　发布者</div><div class="title">发布审计悬赏</div>'
            )
            name = st.text_input(
                "审计订单名称",
                "MATH-500 · VSR" if is_real else "MiniMath",
                max_chars=48,
                key="order-" + str(is_real),
            )
            v = st.selectbox(
                "起始评分器",
                ["v1", "v2"],
                format_func=lambda x: (
                    ("v1 · VSR 档案原判" if is_real else "v1.0 · 字符串匹配")
                    if x == "v1"
                    else "v2 · 本地有理数等价"
                ),
            )
            budget = st.number_input("预算 · 模拟积分", 10, 10000, 100, 10)
            st.caption(
                "8,000 条公开记录中有 5,709 条可按精确有理数复核。只计最终数值，不评价解题过程。每单涵盖初审和一次复审。"
                if is_real
                else "3 道题 · 6 个回答 · 允许等值分数和有限小数。一次预算涵盖初审与一次修复复审。"
            )
            if st.form_submit_button(
                "锁定预算并发布 →", type="primary", width="stretch"
            ):
                try:
                    switch(
                        db.create(name, budget, v, vsr.DATASET if is_real else "mini")[
                            "id"
                        ]
                    )
                except ValueError as e:
                    st.error(str(e))
        if is_real:
            if btn("一键复跑完整订单 · 100 积分"):
                try:
                    with st.spinner("正在验签、复算、分账和复审…"):
                        result = execute(db)
                    switch(result["id"])
                except (ValueError, subprocess.SubprocessError) as e:
                    st.error(str(e))
            st.caption(
                "快捷回放使用固定 v1 订单和三条真实记录。上方表单可自选预算并逐步操作。"
            )
            vsr_view.source_links()
    if is_real:
        arena_view.show(db, switch, html)
    records()
    st.stop()

v, s = order["version"], active(order)
cert = s["certificate"]
checked = s["checked"]
if vsr.real(order["spec"]):
    vsr_view.order_view(order, run, ledger)
else:
    stage = (
        5
        if order["closed"] or v == "v2" or s["settled"]
        else 4
        if len(s["audits"]) == 2
        else 3
        if checked or s["claims"]
        else 2
    )
    steps = ["发布", "挑战", "复验", "结算", "认证"]
    html(
        '<div class="steps">'
        + "".join(
            f'<span class="step {"done" if i < stage else "now" if i == stage else ""}">0{i}　{label}</span>'
            for i, label in enumerate(steps, 1)
        )
        + "</div>"
    )
    html(
        f'<div class="row"><div class="title">{escape(order["spec"]["name"])}　<span class="tag">{v}.0</span></div><span class="tiny">SYNTHETIC　/　{order["id"][:8]}　·　{order["commitment"][:10]}</span></div>'
    )
    left, right = st.columns([1.6, 1], gap="medium")
    with left:
        if v == "v2" and "v1" in order["versions"]:
            a, b = st.columns(2)
            with a:
                panel("原始排名", scores("v1"), "v1　/　字符串")
            with b:
                panel("复审排名", scores("v2"), "v2　/　有理数")
            st.caption("六个模型回答未变。只改评分规则，冠军从 B 变成 A。")
        else:
            panel("你会选哪个模型？", scores(v), "Model leaderboard　/　合成样例")
        if cert:
            revoked = cert["revoked"]
            html(
                f'<div class="ticket {"bad" if revoked else ""}"><div class="eyebrow">Certificate　/　{v} · {"Revoked" if revoked else "Verified"}</div><div class="title">{"认证已撤销" if revoked else "限定范围审计通过"}</div><div>{"撤销原因 · " + escape(revoked["reason"]) if revoked else "6/6 项判定 · 2 个模拟审计身份 · 0 个未解决根因"}</div><div class="codeid">{cert["id"][:32]} · {cert["evidence"]["at"][:19]} UTC</div></div>'
            )
        elif order["closed"]:
            st.warning("订单已关闭，未认证。未发放的积分已退回。")
        elif s["settled"]:
            st.warning("v1 未通过 · 同一根因造成两次误拒。修复版须重新提交两份审计。")
            if btn("发布 v2 并重新评分 →", type="primary"):
                run("repair")
        elif checked:
            mismatches = [r for r in s["rows"].values() if r["mismatch"]]
            html(
                f'<div class="ticket {"bad" if mismatches else ""}"><div class="eyebrow">Validator　/　Math-Verify {s["external"]["version"]} · 6/6</div><div class="title">{len(mismatches)} 处误判 · {len(s["unresolved"])} 个根因</div><div>{"1/2 与 0.5、1/4 与 0.25 数值相同。原评分器只比较文本。" if mismatches else "六项判分与预标真值、精确有理数和 Math-Verify 一致。"}</div></div>'
            )
            if not s["audits"] and not s["claims"] and mismatches:
                st.info("当前无人领取悬赏。可先在下方补充挑战，再进入独立审计。")
            if len(s["audits"]) < 2:
                st.caption(
                    "第二份 · Math-Verify 0.9.0 对照"
                    if s["audits"]
                    else "第一份 · 十进制转整数交叉相乘"
                )
                previous = {c["uid"] for c in s["claims"] + s["audits"]}
                choices = [3, 4, 1, 2]
                who = st.selectbox(
                    "模拟审计者 · 同版禁止自审",
                    choices,
                    index=next(i for i, x in enumerate(choices) if x not in previous),
                    format_func=lambda u: f"UID {u} · {ACTORS[u]}",
                    key=f"{v}-{len(s['audits'])}-aud",
                )
                if btn(f"运行第 {len(s['audits']) + 1} 份独立审计 →", type="primary"):
                    run("audit", uid=who)
            elif btn("结算奖励并检查认证 →", type="primary"):
                run("settle")
        elif v == "v2":
            if btn("复核六项判分 →", type="primary"):
                run("verify")
        panel(
            "逐题判分",
            grid(v)
            + '<div class="note">允许等值分数或小数。✓ 表示当前评分器给分。</div>',
            "Evidence　/　" + order["spec"][v]["grader"],
        )
        if not order["closed"] and not s["settled"] and not s["audits"]:
            if v == "v1" and not checked and s["claims"]:
                if btn("验证者复算全部判定 →", type="primary"):
                    run("verify")
            with st.expander("提交判分异议", expanded=v == "v1" and not checked):
                a, b = st.columns(2)
                options = list(evaluate(order["spec"], v))
                case = a.selectbox(
                    "申请改判",
                    options,
                    index=2 if s["claims"] else 0,
                    format_func=lambda k: f"{k[:2]} · Model {k[-1]}",
                    key=f"pick-{v}-{len(s['claims'])}",
                )
                user = b.selectbox(
                    "挑战矿工",
                    [1, 2],
                    index=min(1, len(s["claims"])),
                    format_func=lambda u: ACTORS[u],
                    key=f"user-{v}-{len(s['claims'])}",
                )
                r = evaluate(order["spec"], v)[case]
                st.caption(
                    f"原回答 {r['answer']}　/　参考 {r['reference']}　/　申请改为{'不给分' if r['accepted'] else '给分'}"
                )
                if btn(
                    "签名提交证据", type="primary" if not s["claims"] else "secondary"
                ):
                    run("challenge", uid=user, case=case)
            if (
                not checked
                and not s["claims"]
                and v == "v1"
                and btn("无人挑战，直接复验")
            ):
                run("verify")
        if cert and not cert["revoked"]:
            with st.expander("演练撤销认证"):
                st.caption("模拟后续复核确认严重问题。保留原凭证与已付报酬。")
                if btn("模拟确认重大缺陷并撤销"):
                    run("revoke", reason="模拟后续裁决：一份审计的独立性失效")
    with right:
        ledger()
        m = metrics(s)
        panel(
            f"{len(s['audits'])} / 2 份审计",
            row("覆盖判定", f"{int(6 * m['coverage'])}/6")
            + row("未解决根因", str(m["unresolved"]) if checked else "待复验"),
            "Audit　/　当前版本",
        )
        status = {
            "first": "首份有效",
            "pending": "待复算",
            "duplicate": "同根因 · 0 分",
            "rejected": "不成立 · 0 分",
        }
        lines = "".join(
            row(ACTORS[c["uid"]] + " · " + c["case"], status[c["status"]])
            for c in s["claims"]
        )
        lines += "".join(row(ACTORS[a["uid"]], "审计验收 · 6/6") for a in s["audits"])
        if lines:
            panel("贡献记录", lines, "SDK · 本地签名已验证")
        if v == "v2" and "v1" in order["versions"]:
            with st.expander("查看 v1 失败记录"):
                old = order["versions"]["v1"]
                st.caption("原始榜单保留 · 两处误拒源于同一评分规则。")
                for c in old["claims"]:
                    st.text(f"{ACTORS[c['uid']]} · {c['case']} · {status[c['status']]}")
        if not order["closed"] and (
            not s["claims"] and not s["audits"] or s["settled"]
        ):
            with st.expander("停止订单"):
                if btn("关闭并退回剩余积分"):
                    run("close")
a, b = st.columns([2, 1])
a.download_button(
    "导出版本、证据与账本 JSON",
    json.dumps(report(order), indent=2, ensure_ascii=False),
    file_name=f"bounty-{order['id'][:8]}.json",
    mime="application/json",
    width="stretch",
)
if b.button("新一轮演示", width="stretch"):
    switch()
records()
st.caption("本地机制模拟 · 角色由单机扮演 · SDK 使用临时身份 · 无真实交易或链上排放")
