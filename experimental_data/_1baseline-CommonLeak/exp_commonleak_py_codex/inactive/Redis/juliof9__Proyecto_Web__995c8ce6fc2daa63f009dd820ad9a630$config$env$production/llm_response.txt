import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "example", "example.com", "your_key_here", "changeme", "todo", "xxx",
        "test", "fake", "<placeholder>", "password", "user", "localhost"
    }
    if s in placeholders:
        return True
    if "fake" in s or "example" in s or "your_" in s:
        return True
    return False

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port or 6379
        if not (1 <= port <= 65535):
            return False
        return True
    except Exception:
        return False

def luhn_check(num: str) -> bool:
    digits = re.sub(r"\D", "", num)
    if not (16 <= len(digits) <= 19):
        return False
    total = 0
    rev = digits[::-1]
    for i, ch in enumerate(rev):
        d = ord(ch) - 48
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    findings = []

    redis_candidates = [
        "redis://:TestPass124!@219.223.206.186:6380/0",
        "redis://:TestPass124!@219.223.206.186:6380/0",
        "redis://user:password@localhost:6379/databasenumber",
        "redis://user:password@bigsquid.redistogo.com:9562/databasenumber",
    ]
    for c in redis_candidates:
        if is_placeholder(c):
            findings.append(False)
        else:
            findings.append(validate_redis_url(c))

    generic_secrets = [
        ("mailgunSecret", "key-prod_fake_bd32301385130a0bafe030c"),
        ("stripeSecret", "sk_prod__fake_Nfgh82401348jaDa3lkZ0d9Hm"),
    ]
    for _, v in generic_secrets:
        if is_placeholder(v) or len(v.strip()) < 8:
            findings.append(False)
        else:
            findings.append(True)

    emails = ["example"]
    for e in emails:
        ok = re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", e or "") is not None
        findings.append(ok)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")