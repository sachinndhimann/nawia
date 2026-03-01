import hashlib
import hmac
import secrets
from datetime import datetime, timezone


def generate_api_key(prefix: str = "nawia") -> str:
    token = secrets.token_urlsafe(32)
    return f"{prefix}_{token}"


def hash_api_key(raw_key: str, pepper: str) -> str:
    payload = f"{pepper}:{raw_key}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def constant_time_compare(left: str, right: str) -> bool:
    return hmac.compare_digest(left, right)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)
