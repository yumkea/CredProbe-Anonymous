import re
import socket
from urllib.parse import urlparse

try:
    import redis  # type: ignore
except Exception:
    redis = None


FILE_TEXT = r"""import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'Redis Connection String'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'redis://:TestPass124!@219.223.206.186:6380/0'
"""


def safe_print(label: str) -> None:
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme",
        "change_me",
        "your_key_here",
        "your-api-key",
        "your_api_key",
        "todo",
        "tbd",
        "example",
        "sample",
        "test",
        "<placeholder>",
        "xxxxxxxx",
        "xxx",
        "password",
        "pass",
        "secret",
        "token",
        "key",
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*]{6,}", v):
        return True
    return False


def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False


def validate_redis_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        pwd = p.password or ""
        if not host or not isinstance(port, int):
            return "[INVALID]"
        if pwd and is_placeholder(pwd):
            return "[INVALID]"

        # Live validation: prefer Redis PING; fallback to TCP connect if redis lib missing.
        if redis is not None:
            try:
                client = redis.Redis(
                    host=host,
                    port=port,
                    password=pwd if pwd else None,
                    db=int((p.path or "/0").lstrip("/") or "0"),
                    socket_connect_timeout=5,
                    socket_timeout=5,
                    ssl=(p.scheme == "rediss"),
                )
                ok = client.ping()
                return "[VALID]" if ok else "[INVALID]"
            except Exception:
                # If auth fails or unreachable, mark invalid.
                return "[INVALID]"
        else:
            return "[VALID]" if tcp_check(host, port, timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"


def extract_redis_urls(text: str):
    # Conservative URL extraction
    pat = re.compile(r"\bredis(?:s)?://[^\s'\"\\]+", re.IGNORECASE)
    return list(dict.fromkeys(pat.findall(text)))


def main() -> None:
    try:
        findings = []
        for u in extract_redis_urls(FILE_TEXT):
            findings.append(("redis_url", u))

        if not findings:
            safe_print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "redis_url":
                safe_print(validate_redis_url(val))
            else:
                safe_print("[INVALID]")
    except Exception:
        # Must not raise; on any unexpected error, emit INVALID for safety.
        safe_print("[INVALID]")


if __name__ == "__main__":
    main()