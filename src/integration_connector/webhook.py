import hashlib
import hmac


def verify_hmac_signature(
    payload: bytes,
    secret: str,
    signature: str,
    prefix: str = "sha256=",
) -> bool:
    if not signature:
        return False
    supplied = signature.removeprefix(prefix)
    expected = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(supplied, expected)
