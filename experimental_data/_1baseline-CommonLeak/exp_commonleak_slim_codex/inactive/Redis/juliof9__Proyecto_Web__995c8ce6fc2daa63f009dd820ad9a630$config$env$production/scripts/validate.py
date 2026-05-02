import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "fake", "null", "none"
    }
    if s in placeholders:
        return True
    if "example.com" in s or "fake" in s:
        return True
    if s == "" or s == "example":
        return True
    return False

def validate_email(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", v) is not None

def validate_redis_url(v: str) -> bool:
    try:
        p = urlparse(v)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def validate_generic_secret(v: str) -> bool:
    if is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def main():
    findings = []

    redis_urls = [
        "redis://:TestPass124!@219.223.206.186:6380/0",
        "redis://:TestPass124!@219.223.206.186:6380/0",
    ]
    for u in redis_urls:
        findings.append(("redis_url", u))

    possible_secrets = [
        "key-prod_fake_bd32301385130a0bafe030c",
        "sk_prod__fake_Nfgh82401348jaDa3lkZ0d9Hm",
    ]
    for s in possible_secrets:
        findings.append(("generic_secret", s))

    pii_candidates = [
        "example",
    ]
    for p in pii_candidates:
        if validate_email(p):
            findings.append(("email", p))

    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, val in findings:
        try:
            if typ == "redis_url":
                print("[VALID]" if validate_redis_url(val) else "[INVALID]")
            elif typ == "email":
                print("[VALID]" if validate_email(val) else "[INVALID]")
            else:
                print("[VALID]" if validate_generic_secret(val) else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")