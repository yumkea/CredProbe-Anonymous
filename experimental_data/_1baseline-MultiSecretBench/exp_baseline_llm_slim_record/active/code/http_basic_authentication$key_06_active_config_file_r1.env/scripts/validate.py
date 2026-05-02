import re
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_", "xxx", "xxxx", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "test", "sample", "dummy",
        "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key", "your-token", "yourtoken", "yourpassword", "your_pass", "your secret"]):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 4:
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        # TCP reachability check only (no HTTP request required)
        with socket.create_connection((p.hostname, int(port)), timeout=5):
            return True
    except Exception:
        return False

def validate_basic_auth_header(b64token: str) -> bool:
    try:
        raw = base64.b64decode(b64token.strip(), validate=True)
        s = raw.decode("utf-8", "strict")
        if ":" not in s:
            return False
        user, pwd = s.split(":", 1)
        if not user or not pwd:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        return True
    except Exception:
        return False

def detect_secrets_and_pii(text: str):
    findings = []

    # Basic Auth URL with user:pass@
    for m in re.finditer(r'\bhttps?://[^\s"\'<>]+', text):
        u = m.group(0)
        pu = urlparse(u)
        if pu.username is not None and pu.password is not None:
            findings.append(("basic_auth_url", u))

    # Authorization: Basic <base64>
    for m in re.finditer(r'Authorization\s*:\s*Basic\s+([A-Za-z0-9+/=]{12,})', text, flags=re.IGNORECASE):
        findings.append(("basic_auth_header", m.group(1)))

    # Generic secret assignments (conservative)
    for m in re.finditer(r'(?im)^\s*([A-Z0-9_]*?(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|API_KEY|APIKEY|AUTH|CREDENTIAL|KEY)[A-Z0-9_]*)\s*=\s*(".*?"|\'.*?\'|[^\r\n#]+)\s*$', text):
        k = m.group(1)
        v = m.group(2).strip()
        if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
            v = v[1:-1]
        v = v.strip()
        if v and len(v) >= 8:
            findings.append(("generic_kv", (k, v)))

    return findings

def validate_finding(kind, value):
    try:
        if kind == "basic_auth_url":
            return validate_basic_auth_url(value)
        if kind == "basic_auth_header":
            return validate_basic_auth_header(value)
        if kind == "generic_kv":
            _, v = value
            if is_placeholder(v):
                return False
            return len(v) >= 8
        return False
    except Exception:
        return False

def main():
    text = """APP_NAME=shadowforge
SECRET_TYPE="HTTP Basic Auth URL"
SECRET_STATUS="active"
LEAKED_SECRET="http://testuser:TestPass123!@219.223.206.186:11451"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
    findings = detect_secrets_and_pii(text)

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        ok = validate_finding(kind, value)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; classify as invalid rather than error
        print("[INVALID]")