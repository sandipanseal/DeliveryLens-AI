from __future__ import annotations

import hashlib
import hmac


def verify_hmac_signature(payload: bytes, supplied_signature: str, secret: str) -> bool:
    if not secret or not supplied_signature:
        return False
    expected = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    normalized = supplied_signature.removeprefix("sha256=")
    return hmac.compare_digest(expected, normalized)


def verify_gitlab_token(supplied_token: str, secret: str) -> bool:
    return bool(secret and supplied_token and hmac.compare_digest(supplied_token, secret))

