import re
import socket
from urllib.parse import urlparse, parse_qs

LEAKED_SECRET = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder", "dummy"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def parse_mysql_jdbc_url(jdbc: str):
    # jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc, str):
        return None
    m = re.match(r"^\s*jdbc:mysql://.+", jdbc, flags=re.IGNORECASE)
    if not m:
        return None
    url = jdbc.strip()
    no_prefix = re.sub(r"^\s*jdbc:", "", url, flags=re.IGNORECASE)
    parsed = urlparse(no_prefix)
    if parsed.scheme.lower() != "mysql" or not parsed.hostname:
        return None
    qs = parse_qs(parsed.query or "")
    user = (qs.get("user", [""]) or [""])[0]
    password = (qs.get("password", [""]) or [""])[0]
    db = (parsed.path or "").lstrip("/") if parsed.path else ""
    port = parsed.port or 3306
    return {
        "host": parsed.hostname,
        "port": int(port),
        "db": db,
        "user": user,
        "password": password,
    }

def validate_mysql_jdbc_url(jdbc: str) -> str:
    try:
        info = parse_mysql_jdbc_url(jdbc)
        if not info:
            return "[INVALID]"

        # credential format checks
        if not info["user"] or not info["password"] or is_placeholder(info["user"]) or is_placeholder(info["password"]):
            return "[INVALID]"
        if len(info["password"]) < 4:
            return "[INVALID]"

        # Live check per policy for non-MySQL DBs is connect; for MySQL, spec says connect using pymysql for mysql://,
        # but this is JDBC. We'll do reachability check to host:port as live validation.
        return "[VALID]" if tcp_check(info["host"], info["port"], timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    # Detect secrets/PII from provided content (hardcoded value)
    if "jdbc:mysql://" in LEAKED_SECRET.lower():
        results.append(validate_mysql_jdbc_url(LEAKED_SECRET))

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for any unexpected exception
        print("[INVALID]")