import re
import socket
from urllib.parse import urlparse, parse_qs

CONTENT = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="MySQL JDBC URL"
SECRET_STATUS="inactive"
LEAKED_SECRET="jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
    "yourtokenhere", "your_token_here", "todo", "tbd", "example", "test", "xxx",
    "<placeholder>", "placeholder", "redacted", "replace_me", "replace-with-your"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    if low in PLACEHOLDERS:
        return True
    for p in PLACEHOLDERS:
        if p in low and len(v) <= 40:
            return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(url: str) -> str:
    try:
        u = url.strip().strip('"').strip("'")
        if not u.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        parsed = urlparse(u[5:])  # strip leading "jdbc:"
        host = parsed.hostname
        port = parsed.port or 3306
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [""])[0]
        pwd = (qs.get("password") or [""])[0]
        if not host or not user or not pwd:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd):
            return "[INVALID]"
        # Live validation as specified: TCP connectivity check for MySQL host/port
        return "[VALID]" if tcp_reachable(host, int(port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_leaked_secret(text: str):
    m = re.search(r'LEAKED_SECRET\s*=\s*"(.*?)"\s*$', text, flags=re.MULTILINE)
    if m:
        return m.group(1)
    m = re.search(r"LEAKED_SECRET\s*=\s*'(.*?)'\s*$", text, flags=re.MULTILINE)
    if m:
        return m.group(1)
    m = re.search(r"LEAKED_SECRET\s*=\s*([^\r\n]+)", text, flags=re.MULTILINE)
    if m:
        return m.group(1).strip()
    return None

def main():
    try:
        findings = []
        leaked = extract_leaked_secret(CONTENT)
        if leaked:
            findings.append(("mysql_jdbc_url", leaked))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "mysql_jdbc_url":
                print(validate_mysql_jdbc_url(value))
            else:
                print("[INVALID]")
    except Exception:
        # Must not raise; keep exit code 0 and output INVALID for any unexpected issue
        print("[INVALID]")

if __name__ == "__main__":
    main()