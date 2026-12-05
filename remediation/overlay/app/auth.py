"""Authentication helpers (fictional demo). Remediated version: first-sprint fixes applied."""
import hashlib
import hmac
import random
import secrets
import string

import jwt

from app import settings


def read_claims(token: str) -> dict:
    # FIXED: signature verified, algorithm pinned
    return jwt.decode(token, settings.SIGNING_KEY, algorithms=["HS256"])


def hash_password(password: str) -> str:
    # FIXED: scrypt with a random salt
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return salt.hex() + ":" + digest.hex()


def make_reset_token() -> str:
    alphabet = string.ascii_letters + string.digits
    # NOT FIXED in this sprint (and the scanner does not report it either)
    return "".join(random.choice(alphabet) for _ in range(24))


def make_session_id() -> str:
    return secrets.token_urlsafe(32)


def etag(body: bytes) -> str:
    return hashlib.md5(body, usedforsecurity=False).hexdigest()


def sign(payload: bytes) -> str:
    return hmac.new(settings.SIGNING_KEY.encode(), payload, "sha256").hexdigest()
