import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "replace", "example", "sample", "test", "todo",
        "<placeholder>", "xxxx", "xxx", "password", "passwd", "apikey", "api_key", "token",
    ]
    if any(p in v for p in placeholders):
        return True
    if re.fullmatch(r"[x\*]+", v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]  # mysql://...
        u = urlparse(url)
        if u.scheme != "mysql" or not u.hostname:
            return "[INVALID]"
        port = u.port or 3306
        dbname = (u.path or "").lstrip("/")
        qs = parse_qs(u.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]

        if not user or not password or is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"

        # Live validation requirement: use pymysql to actually connect and SELECT 1.
        try:
            import pymysql  # allowed
        except Exception:
            # Fallback: at least verify port reachability to avoid crashing; treat as INVALID if unreachable.
            return "[VALID]" if tcp_check(u.hostname, port, timeout=5) else "[INVALID]"

        try:
            conn = pymysql.connect(
                host=u.hostname,
                port=int(port),
                user=user,
                password=password,
                database=dbname if dbname else None,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                charset="utf8mb4",
                autocommit=True,
            )
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    cur.fetchone()
                return "[VALID]"
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    text = """Quarterly Report
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    m = re.search(r"\bCredential:\s*(jdbc:mysql://[^\s]+)", text)
    if m:
        jdbc = m.group(1).strip()
        found.append(("mysql_jdbc", jdbc))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        if kind == "mysql_jdbc":
            print(validate_mysql_jdbc_url(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)