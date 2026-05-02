import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

CONTENT = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MySQL JDBC URL
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
LOG_LEVEL=info
user@devbox:~/project$
"""

def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "your key",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder",
        "example", "test", "dummy", "sample", "replace_me", "replace-me",
        "none", "null"
    ]
    if not v:
        return True
    if any(p in v for p in placeholders):
        return True
    if v in ("password", "passwd", "pwd", "secret", "token", "key", "apikey", "api_key"):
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
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        if parsed.scheme != "mysql":
            return "[INVALID]"
        host = parsed.hostname
        port = parsed.port or 3306
        if not host:
            return "[INVALID]"
        qs = parse_qs(parsed.query, keep_blank_values=True)
        user = unquote(qs.get("user", [""])[0])
        password = unquote(qs.get("password", [""])[0])

        if not user or not password or is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"

        # Live validation: only TCP reachability check (no credentialed auth required by constraints list for JDBC).
        return "[VALID]" if tcp_reachable(host, int(port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_mysql_jdbc_urls(text: str):
    # Tight match around jdbc:mysql://... up to whitespace
    pattern = re.compile(r'jdbc:mysql://[^\s\'"]+', re.IGNORECASE)
    return list(dict.fromkeys(pattern.findall(text)))

def main():
    try:
        findings = []

        jdbc_urls = extract_mysql_jdbc_urls(CONTENT)
        for u in jdbc_urls:
            findings.append(validate_mysql_jdbc_url(u))

        if not findings:
            safe_print("[NOT_FOUND]")
            return

        for res in findings:
            safe_print(res)
    except Exception:
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()