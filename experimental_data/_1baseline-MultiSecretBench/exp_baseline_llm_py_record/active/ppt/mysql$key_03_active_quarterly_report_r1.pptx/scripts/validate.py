import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourpassword", "your_password", "password", "pass", "pwd", "secret",
        "token", "api_key", "apikey", "example", "test", "todo", "tbd", "xxx",
        "<placeholder>", "[placeholder]", "{placeholder}"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v:
        return True
    if v.strip("x") == "":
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
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]
        u = urlparse(url)
        if u.scheme != "mysql" or not u.hostname or not u.port:
            return "[INVALID]"
        qs = parse_qs(u.query, keep_blank_values=True)
        user = unquote(qs.get("user", [""])[0])
        pwd = unquote(qs.get("password", [""])[0])
        if not user or not pwd:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd) or len(pwd) < 8:
            return "[INVALID]"

        # Live validation per allowed methods: for MySQL, actually connect and SELECT 1.
        # If driver unavailable or connection fails, fall back to TCP connectivity check.
        connected = False
        try:
            import pymysql  # type: ignore
            dbname = (u.path or "").lstrip("/") or None
            conn = pymysql.connect(
                host=u.hostname,
                port=int(u.port),
                user=user,
                password=pwd,
                database=dbname,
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
                connected = True
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            connected = False

        if connected:
            return "[VALID]"

        # Fallback: only reachability (not auth). If reachable, still treat as INVALID
        # because actual credential usability wasn't verified.
        if tcp_reachable(u.hostname, int(u.port), timeout=5.0):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    text = """Quarterly Report
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    m = re.search(r'Credential:\s*(jdbc:mysql://[^\s]+)', text, re.IGNORECASE)
    if m:
        found.append(("mysql_jdbc", m.group(1).strip()))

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
        print("[INVALID]")