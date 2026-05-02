import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

LEAKED = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

PLACEHOLDERS = {
    "changeme", "change_me", "your_password", "your_pass", "your_passwd", "your_pwd",
    "your_token", "your_key", "your_api_key", "yourapikey", "your_api_key_here",
    "your_secret", "your_secret_here", "todo", "tbd", "example", "test", "xxx",
    "<placeholder>", "placeholder", "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "placeholder" in v:
        return True
    if v.startswith("your_"):
        return True
    if v in {"password", "secret", "token", "apikey", "api_key", "key"}:
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc: str) -> bool:
    if not jdbc.startswith("jdbc:mysql://"):
        return False
    url = jdbc[len("jdbc:"):]
    p = urlparse(url)
    if p.scheme != "mysql":
        return False
    host = p.hostname
    port = p.port or 3306
    if not host:
        return False

    qs = parse_qs(p.query or "")
    user = unquote(qs.get("user", [""])[0] or "")
    password = unquote(qs.get("password", [""])[0] or "")

    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    if len(password) < 8:
        return False
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return False

    # Live validation: attempt real MySQL auth if library available, else fallback to TCP reachability.
    try:
        import pymysql
        conn = None
        try:
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=(p.path.lstrip("/") or None),
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                autocommit=True,
                charset="utf8mb4",
            )
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        except Exception:
            return False
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return tcp_reachable(host, port, timeout=5.0)

def main():
    found = []

    # Detect MySQL JDBC URL in provided text content (already extracted value).
    if LEAKED.startswith("jdbc:mysql://"):
        found.append(("mysql_jdbc_url", LEAKED))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "mysql_jdbc_url":
                ok = validate_mysql_jdbc_url(value)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for unexpected issues
        print("[INVALID]")