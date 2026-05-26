# backend/utils/hashing.py
# ─────────────────────────────────────────────
# bcrypt password hashing via passlib
# ─────────────────────────────────────────────
from passlib.context import CryptContext

# bcrypt is the gold standard — slow by design, making brute-force costly
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    """Hash a plain-text password. Store ONLY the returned hash."""
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Return True if plain_password matches the stored hash."""
    return pwd_context.verify(plain_password, hashed_password)
