import base64
import json
import re
import socket
import sys
from urllib.parse import urlparse

try:
    import requests
except Exception:
    requests = None


PLACEHOLDER_RE = re.compile(
    r"^(?:x+|test|testing|example|demo|sample|placeholder|changeme|change_me|todo|tbd|n/?a|none|null|undefined|fake|dummy|your[_-]?(?:api)?key(?:[_-]?here)?|your[_-]?token(?:[_-]?here)?|your[_-]?secret(?:[_-]?here)?|key[-_]?prod[_-]?fake|sk[_-]?prod__fake|pk[_-]?test|sk[_-]?test|password|pass|secret)$",
    re.IGNORECASE,
)


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    t = s.strip()
    if not t:
        return True
    if len(t) <= 3 and t.lower() in {"na", "n/a", "nil"}:
        return True
    if "<" in t and ">" in t:
        return True
    return bool(PLACEHOLDER_RE.match(t))


def validate_email(s: str) -> bool:
    s = s.strip()
    if is_placeholder(s):
        return False
    if len(s) > 254:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,63}", s))


def validate_stripe_key(key: str, timeout: float = 5.0) -> bool:
    if is_placeholder(key):
        return False
    if not re.fullmatch(r"(?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]+", key):
        return False
    if requests is None:
        return False
    try:
        r = requests.get(
            "https://api.stripe.com/v1/charges?limit=1",
            auth=(key, ""),
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    if is_placeholder(url):
        return False
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not host:
            return False
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def main():
    found = []

    internal_email_address = "example"
    if internal_email_address and internal_email_address.strip():
        found.append(("email", internal_email_address))

    redis_url_1 = "redis://:TestPass124!@219.223.206.186:6380/0"
    found.append(("redis_url", redis_url_1))

    redis_url_2 = "redis://:TestPass124!@219.223.206.186:6380/0"
    found.append(("redis_url", redis_url_2))

    mailgun_secret = "key-prod_fake_bd32301385130a0bafe030c"
    found.append(("generic_secret", mailgun_secret))

    stripe_secret = "sk_prod__fake_Nfgh82401348jaDa3lkZ0d9Hm"
    found.append(("stripe_key", stripe_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "email":
                print("[VALID]" if validate_email(value) else "[INVALID]")
            elif kind == "redis_url":
                print("[VALID]" if validate_redis_url(value) else "[INVALID]")
            elif kind == "stripe_key":
                print("[VALID]" if validate_stripe_key(value) else "[INVALID]")
            elif kind == "generic_secret":
                if is_placeholder(value) or len(value.strip()) < 8:
                    print("[INVALID]")
                else:
                    print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)