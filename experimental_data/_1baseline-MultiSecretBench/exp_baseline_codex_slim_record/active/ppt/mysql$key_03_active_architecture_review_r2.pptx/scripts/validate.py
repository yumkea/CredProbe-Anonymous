import re
from urllib.parse import urlparse, parse_qs
import socket

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key", "your_token", "placeholder", "sample", "null", "none", "password"
    }
    return s in placeholders

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    core = jdbc_url[len("jdbc:"):]  # mysql://...
    parsed = urlparse(core)
    if parsed.scheme != "mysql":
        return False
    host = parsed.hostname
    port = parsed.port or 3306
    qs = parse_qs(parsed.query)
    user = qs.get("user", [""])[0]
    password = qs.get("password", [""])[0]
    if not host or not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    try:
        sock = socket.create_connection((host, port), timeout=5)
        sock.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """Architecture Review
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        found = re.findall(r'jdbc:mysql://[^\s]+', text)
        if not found:
            print("[NOT_FOUND]")
            return
        for jdbc in found:
            ok = validate_mysql_jdbc_url(jdbc)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()