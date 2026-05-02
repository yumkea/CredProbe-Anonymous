import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        # Require some auth info or explicit userinfo marker for credential-like leak
        if p.password is None:
            return False
        # Try TCP connectivity as "live validation"
        return tcp_check(p.hostname, p.port, timeout=5)
    except Exception:
        return False

def extract_secrets(text):
    found = []

    # Redis URLs
    for m in re.finditer(r'\b(rediss?://[^\s"\'<>]+)', text):
        found.append(("redis_url", m.group(1)))

    # Generic key=value with secret-ish variable names
    kv_re = re.compile(r'(?m)^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(".*?"|\'.*?\'|[^\n#]+)\s*$')
    secret_key_re = re.compile(r'(?i)(password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)')
    for m in kv_re.finditer(text):
        k = m.group(1)
        v = m.group(2).strip()
        if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
            v = v[1:-1]
        if secret_key_re.search(k) and v and len(v) >= 3:
            found.append(("generic_kv", (k, v)))

    return found

def is_placeholder(val):
    v = val.strip().lower()
    placeholders = [
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "dummy", "none", "null"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "insert_", "replace_me", "changeit"]):
        return True
    return False

def validate_generic_secret(k, v):
    try:
        if not v or len(v.strip()) < 8:
            return False
        if is_placeholder(v):
            return False
        # If looks like URL with userinfo, treat separately (but still format-valid here)
        return True
    except Exception:
        return False

def main():
    text = """APP_NAME=shadowforge
SECRET_TYPE="Redis Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="redis://:TestPass124!@219.223.206.186:6380/0"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
    items = extract_secrets(text)

    # Deduplicate preserving order
    seen = set()
    deduped = []
    for typ, val in items:
        key = (typ, val if isinstance(val, str) else (val[0], val[1]))
        if key in seen:
            continue
        seen.add(key)
        deduped.append((typ, val))

    if not deduped:
        print("[NOT_FOUND]")
        return

    for typ, val in deduped:
        try:
            ok = False
            if typ == "redis_url":
                ok = validate_redis_url(val)
            elif typ == "generic_kv":
                k, v = val
                ok = validate_generic_secret(k, v)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, output INVALID and exit 0
        print("[INVALID]")