import re
import socket
from urllib.parse import urlparse, parse_qs

def safe_print(label):
    print(label)

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "todo", "tbd",
        "placeholder", "<placeholder>", "example", "test", "xxx", "xxxxx",
        "default", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v or "your " in v:
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def mysql_connect_check(host, port, user, password, db=None, timeout=5):
    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=db,
            connect_timeout=timeout,
            read_timeout=timeout,
            write_timeout=timeout,
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def parse_jdbc_mysql(jdbc_url: str):
    # supports: jdbc:mysql://host:port/db?...
    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return None
    u = "mysql://" + s[len("jdbc:mysql://"):]
    parsed = urlparse(u)
    host = parsed.hostname
    port = parsed.port or 3306
    db = parsed.path.lstrip("/") if parsed.path else None
    qs = parse_qs(parsed.query or "", keep_blank_values=True)
    q_user = (qs.get("user") or [None])[0]
    q_pass = (qs.get("password") or [None])[0]
    return {
        "host": host,
        "port": port,
        "db": db if db else None,
        "q_user": q_user,
        "q_pass": q_pass,
    }

def validate_mysql_entry(jdbc_url, username, password):
    # Prefer explicit properties (username/password) over URL query.
    try:
        info = parse_jdbc_mysql(jdbc_url)
        if not info or not info["host"]:
            return False
        u = username if username is not None and username.strip() != "" else info["q_user"]
        p = password if password is not None and password.strip() != "" else info["q_pass"]
        if not u or not p:
            return False
        if is_placeholder(u) or is_placeholder(p):
            return False
        # Try real auth; if cannot even reach port, treat as invalid for usability
        if not tcp_check(info["host"], int(info["port"]), timeout=5.0):
            return False
        return mysql_connect_check(info["host"], int(info["port"]), u, p, db=info["db"], timeout=5)
    except Exception:
        return False

def main():
    found_any = False
    results = []

    # Extracted from provided file content (hardcoded)
    entries = [
        {
            "jdbc_url": "jdbc:mysql://121.40.48.98:3306/chiot?autoReconnect=true&useUnicode=true&characterEncoding=utf-8&zeroDateTimeBehavior=convertToNull",
            "username": "iotadmin",
            "password": "uIkjy1huic",
        },
        # URL contains user/password in query
        {
            "jdbc_url": "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!",
            "username": "chadmin",
            "password": "chadmin",
        },
        {
            "jdbc_url": "jdbc:mysql://10.79.26.211:3306/chiot?autoReconnect=true&useUnicode=true&zeroDateTimeBehavior=convertToNull&characterEncoding=utf-8&noDatetimeStringSync=true",
            "username": "test",
            "password": "test",
        },
    ]

    # Validate each credential set as a secret
    for e in entries:
        found_any = True
        ok = False
        try:
            ok = validate_mysql_entry(e["jdbc_url"], e["username"], e["password"])
        except Exception:
            ok = False
        results.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")
        return

    for r in results:
        safe_print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, treat as invalid findings if any,
        # otherwise NOT_FOUND. But avoid printing extra lines; here print a single INVALID.
        try:
            safe_print("[INVALID]")
        except Exception:
            pass