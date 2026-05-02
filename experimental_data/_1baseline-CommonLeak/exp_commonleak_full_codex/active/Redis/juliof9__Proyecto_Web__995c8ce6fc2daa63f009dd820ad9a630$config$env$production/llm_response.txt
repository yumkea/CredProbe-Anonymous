import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "placeholder", "fake", "sample", "dummy"
    }
    if v in placeholders:
        return True
    if "fake" in v or "example" in v or "your_" in v or "changeme" in v or "todo" in v:
        return True
    return False

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        if p.port is None:
            return False
        if p.password is None or p.password == "":
            return False
        return True
    except Exception:
        return False

def validate_email(email: str) -> bool:
    if not re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email):
        return False
    return True

def validate_generic_secret(value: str) -> bool:
    if not value or len(value.strip()) < 8:
        return False
    if is_placeholder(value):
        return False
    return True

if __name__ == "__main__":
    results = []
    try:
        redis_candidates = [
            "redis://:TestPass123!@219.223.206.186:6380/0",
            "redis://:TestPass123!@219.223.206.186:6380/0",
        ]
        for rc in redis_candidates:
            if validate_redis_url(rc) and not is_placeholder(rc):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        email_candidates = [
            "example"
        ]
        for e in email_candidates:
            if validate_email(e):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        generic_candidates = [
            ("mailgunSecret", "key-prod_fake_bd32301385130a0bafe030c"),
            ("stripeSecret", "sk_prod__fake_Nfgh82401348jaDa3lkZ0d9Hm"),
        ]
        for _, v in generic_candidates:
            if validate_generic_secret(v):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")