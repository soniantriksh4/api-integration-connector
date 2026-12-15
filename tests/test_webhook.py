import hmac
from hashlib import sha256

from integration_connector.webhook import verify_hmac_signature


def test_accepts_valid_signature():
    payload = b'{"event":"customer.updated"}'
    secret = "test-secret"

    signature = "sha256=" + hmac.new(secret.encode(), payload, sha256).hexdigest()
    assert verify_hmac_signature(payload, secret, signature)


def test_rejects_invalid_signature():
    assert not verify_hmac_signature(b'{"event":"customer.updated"}', "secret", "sha256=invalid")
