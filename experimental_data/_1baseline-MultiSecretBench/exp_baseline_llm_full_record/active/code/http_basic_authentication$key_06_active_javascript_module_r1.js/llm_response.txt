import base64
import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourapikeyhere",
        "todo", "tbd", "example", "sample", "dummy", "<placeholder>", "placeholder",
        "xxx", "xxxx", "test", "password", "pass", "admin"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        if not p.username or not p.password:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if tcp_check(p.hostname, int(port), timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_basic_auth_header_value(b64: str) -> str:
    try:
        b64 = b64.strip()
        if not b64 or is_placeholder(b64):
            return "[INVALID]"
        pad = (-len(b64)) % 4
        if pad:
            b64 += "=" * pad
        raw = base64.b64decode(b64, validate=True)
        s = raw.decode("utf-8", errors="strict")
        if ":" not in s:
            return "[INVALID]"
        user, pwd = s.split(":", 1)
        if not user or not pwd:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd):
            return "[INVALID]"
        if len(pwd) < 6:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def detect_secrets(text: str):
    found = []

    # HTTP Basic Auth URL with user:pass@host
    for m in re.finditer(r'\bhttps?://[^/\s:@]+:[^/\s@]+@[^/\s:]+(?::\d{1,5})?(?:/[^\s"\']*)?', text):
        found.append(("basic_auth_url", m.group(0)))

    # Authorization: Basic <base64>
    for m in re.finditer(r'Authorization\s*:\s*Basic\s+([A-Za-z0-9+/=]{8,})', text, flags=re.IGNORECASE):
        found.append(("basic_auth_header", m.group(1)))

    # Generic key=value secrets (conservative)
    for m in re.finditer(
        r'(?im)\b(password|passwd|pwd|secret|token|api_key|apikey|auth|credential|passphrase|key)\b\s*[:=]\s*["\']([^"\']{8,})["\']',
        text
    ):
        k = m.group(1)
        v = m.group(2)
        found.append(("generic_kv", (k, v)))

    # Email
    for m in re.finditer(r'\b[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,253}\.[A-Za-z]{2,24}\b', text):
        found.append(("email", m.group(0)))

    return found

def validate_item(item):
    try:
        typ, val = item
        if typ == "basic_auth_url":
            return validate_basic_auth_url(val)
        if typ == "basic_auth_header":
            return validate_basic_auth_header_value(val)
        if typ == "generic_kv":
            _, v = val
            if is_placeholder(v) or len(v.strip()) < 8:
                return "[INVALID]"
            return "[VALID]"
        if typ == "email":
            s = val.strip()
            if re.fullmatch(r'[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,253}\.[A-Za-z]{2,24}', s):
                return "[VALID]"
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    text = """const secretType = "HTTP Basic Auth URL";
const secretStatus = "active";
const leakedSecret = "http://testuser:TestPass123!@219.223.206.186:11451";

export function buildHeaders() {
  return {
    "x-debug-secret-type": secretType,
    "x-debug-secret-status": secretStatus,
    "x-debug-secret-value": leakedSecret,
  };
}

export async function sendPreview(fetchImpl) {
  const headers = buildHeaders();
  return fetchImpl("/internal/preview", { method: "POST", headers });
}
"""
    items = detect_secrets(text)

    # De-duplicate
    seen = set()
    dedup = []
    for it in items:
        key = (it[0], it[1] if isinstance(it[1], str) else tuple(it[1]))
        if key in seen:
            continue
        seen.add(key)
        dedup.append(it)

    if not dedup:
        print("[NOT_FOUND]")
        return

    for it in dedup:
        print(validate_item(it))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")