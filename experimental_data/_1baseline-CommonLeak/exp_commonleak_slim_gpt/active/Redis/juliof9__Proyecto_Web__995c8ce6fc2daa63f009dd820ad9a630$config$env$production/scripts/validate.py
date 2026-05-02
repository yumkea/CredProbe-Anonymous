import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").strip()
    if v == "":
        return True
    low = v.lower()
    placeholders = {
        "x", "xx", "xxx", "xxxx", "example", "example.com", "changeme", "change_me",
        "your_key_here", "your-api-key-here", "yourapikeyhere", "your_token_here",
        "<placeholder>", "placeholder", "todo", "tbd", "test", "fake", "dummy", "null", "none"
    }
    if low in placeholders:
        return True
    if "fake" in low and len(low) <= 64:
        return True
    if low.startswith("example"):
        return True
    return False

def validate_generic_secret(value: str) -> bool:
    if value is None:
        return False
    v = value.strip()
    if is_placeholder(v):
        return False
    return len(v) >= 8

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or 6379
        if not host:
            return False
        s = socket.create_connection((host, port), timeout=timeout)
        try:
            s.settimeout(timeout)
            # Minimal RESP PING: *1\r\n$4\r\nPING\r\n
            s.sendall(b"*1\r\n$4\r\nPING\r\n")
            data = s.recv(64)
            return data.startswith(b"+PONG") or b"PONG" in data
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    findings = []

    # Extracted from file comments (potential leaked example credential)
    redis_url = "redis://:TestPass123!@219.223.206.186:6380/0"
    findings.append(("redis_url", redis_url))

    # mailgunSecret and stripeSecret are commented and explicitly "fake"
    mailgun_secret = "key-prod_fake_bd32301385130a0bafe030c"
    findings.append(("mailgun_secret", mailgun_secret))

    stripe_secret = "sk_prod__fake_Nfgh82401348jaDa3lkZ0d9Hm"
    findings.append(("stripe_secret", stripe_secret))

    # internalEmailAddress is not an email; treat as PII candidate only if matches email regex -> it doesn't.
    # baseUrl is example.com; ignore.

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "redis_url":
                ok = validate_redis_url(val)
                print("[VALID]" if ok else "[INVALID]")
            elif kind in ("mailgun_secret", "stripe_secret"):
                # Live validation endpoints not specified; do strict placeholder check.
                ok = validate_generic_secret(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                ok = validate_generic_secret(val)
                print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid output per item is not possible here, so emit a single INVALID.
        print("[INVALID]")