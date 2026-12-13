"""Local actors. In-memory SDK keys never touch the user's wallet."""

import os
from functools import lru_cache

from bittensor import CRYPTO_SR25519, http_auth, sp_core

from bounty.protocol import canonical, digest


@lru_cache(maxsize=8)
def key(uid):
    return sp_core.Keypair.create_from_seed(os.urandom(32))


def receipt(uid, payload):
    actor, receiver = key(uid), key(0).ss58_address
    body = canonical(payload)
    path = "/benchmark-bounty/" + payload["role"]
    headers = http_auth.sign(
        actor, method="POST", path=path, body=body, receiver_ss58=receiver
    )
    caller = http_auth.verify(
        headers,
        body,
        method="POST",
        path=path,
        self_hotkey_ss58=receiver,
        expected_crypto_type=CRYPTO_SR25519,
    )
    if caller.hotkey_ss58 != actor.ss58_address:
        raise ValueError("身份验证失败")
    return dict(
        uid=uid,
        hotkey=caller.hotkey_ss58,
        validator=receiver,
        payload_hash=digest(payload),
        sdk_verified=True,
        headers=headers,
        payload=payload,
    )


def audit_labels(spec, method):
    """Check the frozen answers, independently of the version under review."""
    from bounty.math500 import vsr

    if vsr.real(spec):
        rows = vsr.scope(spec)
        if method == "Math-Verify":
            return dict(vsr.math_result()["labels"])
        return vsr.cross_check(rows)
    items = spec["items"]
    if method == "Math-Verify":
        from bounty.audit.validator import math_verify

        result = math_verify()["synthetic"]
        return {
            q["id"] + m: result[m][idx]["math_verify"] == "accepted"
            for idx, q in enumerate(items)
            for m in "AB"
        }
    from decimal import Decimal

    def ratio(value):
        if "/" in value:
            left, right = value.split("/")
            return int(left), int(right)
        return Decimal(value).as_integer_ratio()

    def same(a, b):
        p, q = ratio(a)
        r, s = ratio(b)
        return p * s == q * r

    return {q["id"] + m: same(q[m], q["gold"]) for q in items for m in "AB"}
