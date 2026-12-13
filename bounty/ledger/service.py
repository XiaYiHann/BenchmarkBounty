"""Transactional API for Streamlit and offline replay."""

import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path

from bounty.audit import miner, validator
from bounty.ledger import certificate, commerce, rewards
from bounty.math500 import vsr
from bounty.protocol import ACTORS, ROOT, active, canonical, digest, fresh, now, publish


def transition(
    order, action, *, buyer=None, uid=None, case=None, labels=None, reason=""
):
    if digest(order["spec"]) != order["commitment"]:
        raise ValueError("任务快照不一致。")
    version, state = order["version"], active(order)
    if order["closed"] and action != "revoke" and action not in commerce.ACTIONS:
        raise ValueError("订单已关闭。")
    rows = validator.evaluate(order["spec"], version)
    real = vsr.real(order["spec"])
    root = vsr.CAUSE if real else validator.ROOT_CAUSE
    event = dict(
        action=action, at=now(), version=version, revision=order["revision"] + 1
    )
    if action in ("challenge", "audit"):
        if uid not in ACTORS or type(uid) is not int:
            raise ValueError("请选择登记过的矿工。")
        event["uid"] = uid
        payload = dict(
            role=action,
            order=order["id"],
            commitment=order["commitment"],
            version=version,
            revision=event["revision"],
            uid=uid,
        )
    if action in commerce.ACTIONS:
        commerce.process(order, event, order["events"], buyer)
    elif action == "challenge":
        if uid not in (1, 2) or state["settled"] or state["audits"] or case not in rows:
            raise ValueError("该轮挑战已结束或证据无效。")
        if sum(c["uid"] == uid for c in state["claims"]) >= 3:
            raise ValueError("本版本每人限三份报告。")
        # The challenger commits to the original judgment and its proposed
        # reversal. Reference audit results are only attached at verification.
        row = {k: v for k, v in rows[case].items() if k not in ("expected", "mismatch")}
        proof = miner.receipt(
            uid, dict(payload, case=case, observed=row, proposed=not row["accepted"])
        )
        state["claims"].append(dict(uid=uid, case=case, status="pending", proof=proof))
        state["checked"] = False
        event["case"] = case
    elif action == "verify":
        if state["settled"] or state["checked"]:
            raise ValueError("已复验。")
        seen = set()
        for c in state["claims"]:
            if not rows[c["case"]]["mismatch"]:
                c["status"] = "rejected"
                continue
            c.update(root=root, status="duplicate" if root in seen else "first")
            seen.add(root)
        state["unresolved"] = (
            [root] if any(r["mismatch"] for r in rows.values()) else []
        )
        state["external"] = validator.check_external(order["spec"])
        if real:
            # The archived projection is pinned, so retain full result hashes
            # plus the disputed rows instead of duplicating 5,709 observations.
            state["size"] = len(rows)
            state["decisions_sha256"] = digest(rows)
            state["rows"] = {k: r for k, r in rows.items() if r["mismatch"]}
            state["analysis"] = vsr.summary(order["spec"])
        else:
            state["rows"] = rows
        state["checked"] = True
    elif action == "audit":
        if not state["checked"] or state["settled"] or len(state["audits"]) >= 2:
            raise ValueError("目前没有开放审计位。")
        if any(c["uid"] == uid for c in state["claims"]):
            raise ValueError("禁止同一版本自审。该身份已经提交挑战。")
        if any(a["uid"] == uid for a in state["audits"]):
            raise ValueError("同一审计身份只计一次。")
        expected = {k: r["expected"] for k, r in rows.items()}
        method = (
            "submitted"
            if labels is not None
            else ("Math-Verify" if state["audits"] else "decimal-cross-product")
        )
        if labels is None:
            labels = miner.audit_labels(order["spec"], method)
        if labels != expected or any(type(v) is not bool for v in labels.values()):
            raise ValueError(f"{len(rows)} 项判定未交齐或与独立参考不符，不计分。")
        proof = miner.receipt(
            uid,
            dict(
                payload,
                labels_sha256=digest(labels),
                decisions_sha256=digest(rows),
                method=method,
            ),
        )
        state["audits"].append(
            dict(uid=uid, method=method, labels=labels, verified=True, proof=proof)
        )
    elif action == "settle":
        rewards.settle(order, state)
        if not state["unresolved"]:
            certificate.issue(order, state)
            rewards.close(order)
    elif action == "repair":
        if version != "v1" or not state["settled"] or not state["unresolved"]:
            raise ValueError("请先完成 v1 审计与结算。")
        order["version"] = "v2"
        order["versions"]["v2"] = fresh()
    elif action == "close":
        if state["audits"] and not state["settled"]:
            raise ValueError("请先完成两次审计与结算。")
        if state["claims"] and not state["settled"]:
            raise ValueError("已收到报告，不能绕过复验或付款。")
        rewards.close(order)
    elif action == "revoke":
        certificate.revoke(state, reason)
        event["reason"] = reason
    else:
        raise ValueError("未知操作。")
    order["events"].append(event)
    order["revision"] += 1


def report(order):
    return dict(
        **order,
        units="hundredths of a simulated point",
        balance=rewards.balance(order),
        proposed_weights=rewards.weights(order),
        simulated=True,
        actors=ACTORS,
        snapshot_sha256=digest(order),
    )


class Store:
    def __init__(self, path=None):
        self.path = Path(path or os.getenv("BOUNTY_DB", ROOT / ".local/orders.db"))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS orders (id TEXT PRIMARY KEY, data BLOB NOT NULL)"
            )

    def create(self, *args):
        order = publish(*args)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(
                "INSERT INTO orders VALUES(?,?)", (order["id"], canonical(order))
            )
        return order

    def read(self, oid):
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute("SELECT data FROM orders WHERE id=?", (oid,)).fetchone()
        return json.loads(row[0]) if row else None

    def update(self, oid, revision, action, **args):
        with closing(sqlite3.connect(self.path, timeout=30)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT data FROM orders WHERE id=?", (oid,)).fetchone()
            if row is None or (order := json.loads(row[0]))["revision"] != revision:
                raise ValueError("订单已有新记录，请刷新后继续。")
            transition(order, action, **args)
            db.execute("UPDATE orders SET data=? WHERE id=?", (canonical(order), oid))
        return order
