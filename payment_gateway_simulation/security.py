import hashlib
import hmac
import os
import time
from dataclasses import dataclass
from typing import Dict, Optional


def _hash_pin(pin: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", pin.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()


def generate_salt() -> str:
    return os.urandom(16).hex()


def hash_pin_with_salt(pin: str, salt: str) -> str:
    return _hash_pin(pin, salt)


def verify_pin(pin: str, salt: str, expected_hash: str) -> bool:
    computed = _hash_pin(pin, salt)
    return hmac.compare_digest(computed, expected_hash)


@dataclass
class TokenRecord:
    token: str
    owner: str
    expires_at_epoch: float


class TokenManager:
    def __init__(self):
        self._tokens: Dict[str, TokenRecord] = {}

    def generate_token(self, owner: str, ttl_seconds: int = 300) -> str:
        token = os.urandom(16).hex()
        expires = time.time() + ttl_seconds
        record = TokenRecord(token=token, owner=owner, expires_at_epoch=expires)
        self._tokens[token] = record
        return token

    def validate_token(self, token: str, owner: Optional[str] = None) -> bool:
        record = self._tokens.get(token)
        if record is None:
            return False
        if owner is not None and record.owner != owner:
            return False
        if time.time() > record.expires_at_epoch:
            # expired: remove and fail
            self._tokens.pop(token, None)
            return False
        return True

    def revoke(self, token: str) -> None:
        self._tokens.pop(token, None)


