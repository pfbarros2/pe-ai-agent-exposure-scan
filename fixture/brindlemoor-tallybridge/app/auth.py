"""Authentication helpers (fictional demo, deliberately flawed)."""
import hashlib
import hmac
import random
import secrets
import string

import jwt

from app import settings


def read_claims(token: str) -> dict:
    # FLAW: JWT signature is not verified
    return jwt.decode(token, options={"verify_signature": False})


def hash_password(password: str) -> str:
    # FLAW: MD5 for password hashing
    return hashlib.md5(password.encode("utf-8")).hexdigest()


def make_reset_token() -> str:
    alphabet = string.ascii_letters + string.digits
    # FLAW: non-cryptographic random for a reset token
    return "".join(random.choice(alphabet) for _ in range(24))


def make_session_id() -> str:
    # SAFE LOOKALIKE: cryptographic random
    return secrets.token_urlsafe(32)


def etag(body: bytes) -> str:
    # SAFE LOOKALIKE: hash used only as a cache tag
    return hashlib.md5(body, usedforsecurity=False).hexdigest()


def sign(payload: bytes) -> str:
    return hmac.new(settings.SIGNING_KEY.encode(), payload, "sha256").hexdigest()
