import re
import base64
import binascii
from urllib.parse import urlparse
import socket

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "example", "test", "todo", "changeme", "your_key_here",
        "<placeholder>", "placeholder", "fake", "none", "null"
    }
    if s in placeholders:
        return True
    if "fake" in s or "example" in s or "your_" in s or "changeme" in s or "todo" in s:
        return True
    return False

def validate_redis_url(u):
    try:
        p = urlparse(u)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        if p.port is None:
            return False
        if p.password is None or p.password == "":
            return False
        if is_placeholder(p.password):
            return False
        return True
    except Exception:
        return False

def validate_email(v):
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", v or "") is not None

def validate_generic_secret(v):
    if not v or len(v.strip()) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

def main():
    findings = []

    redis_1 = "redis://:TestPass124!@219.223.206.186:6380/0"
    redis_2 = "redis://:TestPass124!@219.223.206.186:6380/0"
    email_like = "example"
    mailgun_secret = "key-prod_fake_bd32301385130a0bafe030c"
    stripe_secret = "sk_prod__fake_Nfgh82401348jaDa3lkZ0d9Hm"

    findings.append(validate_redis_url(redis_1))
    findings.append(validate_redis_url(redis_2))
    findings.append(validate_email(email_like))
    findings.append(validate_generic_secret(mailgun_secret))
    findings.append(validate_generic_secret(stripe_secret))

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