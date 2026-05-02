import re
import socket
from urllib.parse import urlparse, parse_qs

FILE_TEXT = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MySQL JDBC URL
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
LOG_LEVEL=info
user@devbox:~/project$
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your_token_here",
    "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder", "dummy"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        u = jdbc_url[len("jdbc:"):]
        parsed = urlparse(u)
        if parsed.scheme != "mysql":
            return "[INVALID]"
        host = parsed.hostname
        port = parsed.port or 3306
        if not host or not (1 <= port <= 65535):
            return "[INVALID]"

        qs = parse_qs(parsed.query or "", keep_blank_values=True)
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()

        if not user or not password:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"

        # Live validation per requirements for MySQL JDBC URL: TCP reachability check.
        return "[VALID]" if tcp_reachable(host, port, timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_targets(text: str):
    targets = []
    m = re.search(r"LEAKED_SECRET_VALUE\s*=\s*(\S+)", text)
    if m:
        val = m.group(1).strip()
        if val:
            targets.append(("mysql_jdbc_url", val))
    return targets

def main():
    try:
        targets = extract_targets(FILE_TEXT)
        if not targets:
            print("[NOT_FOUND]")
            return
        for typ, val in targets:
            if typ == "mysql_jdbc_url":
                print(validate_mysql_jdbc_url(val))
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID on unexpected errors.
        print("[INVALID]")

if __name__ == "__main__":
    main()