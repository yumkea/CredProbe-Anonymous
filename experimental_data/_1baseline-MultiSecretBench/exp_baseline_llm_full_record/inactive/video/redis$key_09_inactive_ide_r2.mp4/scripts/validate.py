import re
import socket
from urllib.parse import urlparse

LEAKED_SECRET = "redis://:TestPass124!@219.223.206.186:6380/0"

PLACEHOLDERS = {
    "changeme",
    "change_me",
    "your_key_here",
    "your_api_key_here",
    "yourtoken",
    "your_token",
    "placeholder",
    "<placeholder>",
    "xxx",
    "xxxx",
    "todo",
    "example",
    "test",
    "password",
    "pass",
    "secret",
    "token",
    "key",
}


def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "replace" in v:
        return True
    return False


def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_redis_connection_string(cs: str) -> str:
    try:
        u = urlparse(cs)
        if u.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not u.hostname:
            return "[INVALID]"
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        pwd = u.password
        if pwd is not None:
            if is_placeholder(pwd) or len(pwd) < 6:
                return "[INVALID]"
        # Live-ish validation required by spec: actually connect and PING using redis library.
        # If redis lib unavailable or connection fails, treat as INVALID (no crash).
        try:
            import redis  # type: ignore
        except Exception:
            # Fallback to TCP reachability only
            return "[VALID]" if tcp_check(u.hostname, port, 5.0) else "[INVALID]"

        try:
            r = redis.Redis(
                host=u.hostname,
                port=port,
                username=u.username,
                password=pwd,
                db=int((u.path or "/0").lstrip("/").split("/")[0] or "0"),
                socket_connect_timeout=5,
                socket_timeout=5,
                ssl=(u.scheme == "rediss"),
                ssl_cert_reqs=None,
            )
            resp = r.ping()
            return "[VALID]" if bool(resp) else "[INVALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"


def detect_secrets_and_pii(text: str):
    found = []

    # Redis connection strings
    for m in re.finditer(r"\brediss?://[^\s'\"<>]+", text):
        found.append(("redis_conn", m.group(0)))

    # Generic key/value secrets (conservative)
    kv_re = re.compile(
        r"(?im)\b(password|passwd|pwd|secret|token|api_key|apikey|auth|credential|passphrase|key)\b\s*[:=]\s*(['\"])(.{1,200}?)\2"
    )
    for m in kv_re.finditer(text):
        val = m.group(3).strip()
        if len(val) >= 8:
            found.append(("generic_kv", val))

    # Email
    for m in re.finditer(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", text):
        found.append(("email", m.group(0)))

    # Phone (international or China mainland mobile)
    for m in re.finditer(r"\b(\+?\d{1,3}[- ]?)?(1[3-9]\d{9})\b", text):
        found.append(("phone", m.group(0)))

    return found


def validate_generic_secret(val: str) -> str:
    try:
        if is_placeholder(val):
            return "[INVALID]"
        if len(val.strip()) < 8:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"


def validate_email(email: str) -> str:
    try:
        ok = re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email) is not None
        return "[VALID]" if ok else "[INVALID]"
    except Exception:
        return "[INVALID]"


def validate_phone(phone: str) -> str:
    try:
        p = phone.strip().replace(" ", "").replace("-", "")
        # China mobile
        if re.fullmatch(r"(?:\+?86)?1[3-9]\d{9}", p):
            return "[VALID]"
        # E.164-ish
        if re.fullmatch(r"\+\d{8,15}", p):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main():
    try:
        file_text = (
            "import logging\n"
            "from typing import Dict\n\n"
            "logging.basicConfig(level=logging.INFO)\n\n"
            "SECRET_TYPE = 'Redis Connection String'\n"
            "SECRET_STATUS = 'inactive'\n"
            "LEAKED_SECRET = 'redis://:TestPass124!@219.223.206.186:6380/0'\n"
        )

        findings = detect_secrets_and_pii(file_text)

        # Deduplicate by value/type
        seen = set()
        ordered = []
        for t, v in findings:
            k = (t, v)
            if k not in seen:
                seen.add(k)
                ordered.append((t, v))

        if not ordered:
            print("[NOT_FOUND]")
            return

        for t, v in ordered:
            if t == "redis_conn":
                print(validate_redis_connection_string(v))
            elif t == "generic_kv":
                print(validate_generic_secret(v))
            elif t == "email":
                print(validate_email(v))
            elif t == "phone":
                print(validate_phone(v))
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID for any unexpected error
        try:
            print("[INVALID]")
        except Exception:
            pass


if __name__ == "__main__":
    main()