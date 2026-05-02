import re
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "todo", "tbd", "example", "sample", "<placeholder>", "placeholder",
        "xxxxxxxx", "xxxxxx", "xxx", "test", "testing"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "your_", "replace_me"]):
        return True
    return False

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return "[INVALID]"
        if not u.hostname or not u.port:
            return "[INVALID]"
        if u.username is None or u.password is None:
            return "[INVALID]"
        if len(u.username) < 1 or len(u.password) < 1:
            return "[INVALID]"
        if is_placeholder(u.username) or is_placeholder(u.password):
            return "[INVALID]"
        # "Live" validation: TCP reachability of host:port
        ok = tcp_connect(u.hostname, int(u.port), timeout=5.0)
        return "[VALID]" if ok else "[INVALID]"
    except Exception:
        return "[INVALID]"

def detect_secrets_and_pii(text: str):
    findings = []

    # HTTP Basic Auth in URL form user:pass@host:port
    for m in re.finditer(r'\bhttps?://[^/\s:@]+:[^/\s@]+@[^/\s:]+:\d{1,5}\b', text):
        findings.append(("basic_auth_url", m.group(0)))

    # Generic key-value patterns (limited; prefer under-reporting)
    for m in re.finditer(r'(?im)^\s*([A-Z0-9_]*(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|API_KEY|APIKEY|KEY|CREDENTIAL)[A-Z0-9_]*)\s*=\s*([^\r\n#]+)\s*$', text):
        k = m.group(1)
        v = m.group(2).strip().strip('"').strip("'")
        if v and not is_placeholder(v) and len(v) >= 8:
            findings.append(("generic_secret_kv", (k, v)))
        elif v:
            findings.append(("generic_secret_kv", (k, v)))

    # Email (none expected, but cover)
    for m in re.finditer(r'\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b', text, flags=re.I):
        findings.append(("email", m.group(0)))

    return findings

def validate_generic_secret_kv(item):
    try:
        _, v = item
        if not v or is_placeholder(v) or len(v) < 8:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def validate_email(email: str) -> str:
    try:
        if re.fullmatch(r'[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}', email, flags=re.I):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    text = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=HTTP Basic Auth URL
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=http://testuser:TestPass124!@219.223.206.186:11451
LOG_LEVEL=info
user@devbox:~/project$
"""
    findings = detect_secrets_and_pii(text)

    # Narrow to the explicit leaked secret value if present
    leaked_match = re.search(r'(?m)^\s*LEAKED_SECRET_VALUE\s*=\s*([^\r\n#]+)\s*$', text)
    if leaked_match:
        leaked_val = leaked_match.group(1).strip()
        # ensure it is included and prioritized
        findings = [("basic_auth_url", leaked_val)] + [f for f in findings if not (f[0] == "basic_auth_url" and f[1] == leaked_val)]

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "basic_auth_url":
                print(validate_basic_auth_url(value))
            elif kind == "generic_secret_kv":
                print(validate_generic_secret_kv(value))
            elif kind == "email":
                print(validate_email(value))
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for safety
        print("[INVALID]")