from __future__ import annotations

import hmac
from hashlib import sha256


class NotionClient:
    def __init__(self, secret: str):
        self.secret = secret.encode() if secret else b""

    def verify_signature(self, body: bytes, signature: str) -> bool:
        expected = hmac.new(self.secret, body, sha256).hexdigest()
        return hmac.compare_digest(expected, signature)
