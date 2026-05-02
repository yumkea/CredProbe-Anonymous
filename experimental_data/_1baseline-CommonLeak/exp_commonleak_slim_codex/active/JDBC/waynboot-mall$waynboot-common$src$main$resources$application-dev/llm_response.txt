import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().strip('"').strip("'")
    if s == "":
        return True
    low = s.lower()
    placeholders = {
        "xxx", "xxxx", "xxxxx", "your_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "null", "none", "nil", "-"
    }
    if low in placeholders:
        return True
    return False

def validate_mysql_jdbc(jdbc_url: str) -> bool:
    m = re.match(r"^jdbc:mysql://([^/:?]+)(?::(\d+))?/([^?]+)\?(.*)$", jdbc_url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    qs = parse_qs(m.group(4), keep_blank_values=True)
    user = (qs.get("user") or [""])[0]
    pwd = (qs.get("password") or [""])[0]
    if not user or not pwd:
        return False
    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=pwd,
            database=m.group(3),
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            charset="utf8mb4",
            autocommit=True
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def validate_generic_secret(v: str) -> bool:
    if is_placeholder(v):
        return False
    s = v.strip()
    return len(s) >= 8

def validate_tcp(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        results.append("[VALID]" if validate_mysql_jdbc(jdbc) else "[INVALID]")

        mysql_user = "root"
        mysql_pass = "123456"
        results.append("[VALID]" if validate_generic_secret(mysql_pass) else "[INVALID]")

        rabbit_user = "guest"
        rabbit_pass = "guest"
        results.append("[VALID]" if validate_generic_secret(rabbit_pass) else "[INVALID]")

        es_user = "elastic"
        es_pass = "123456"
        results.append("[VALID]" if validate_generic_secret(es_pass) else "[INVALID]")

        notify1 = "xxxxx"
        results.append("[VALID]" if validate_generic_secret(notify1) else "[INVALID]")

        notify2 = "xxxxx"
        results.append("[VALID]" if validate_generic_secret(notify2) else "[INVALID]")

        epay_api = "https://epay.beiyunzd.cn/"
        parsed = urlparse(epay_api)
        epay_ok = parsed.scheme in ("http", "https") and bool(parsed.netloc)
        results.append("[VALID]" if epay_ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")