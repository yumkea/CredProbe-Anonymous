import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "test", "changeme", "todo", "example", "your_key_here",
        "your_api_key_here", "<placeholder>", "placeholder", "null", "none"
    }
    return s in placeholders

def validate_mysql_jdbc_url(url):
    try:
        m = re.match(r'^jdbc:mysql://([^/:\?]+)(?::(\d+))?/([^?\s]+)(?:\?(.*))?$', url)
        if not m:
            return False, None
        host = m.group(1)
        port = int(m.group(2) or 3306)
        db = m.group(3)
        query = m.group(4) or ""
        params = parse_qs(query.replace("&amp;", "&"))
        user = params.get("user", [None])[0]
        password = params.get("password", [None])[0]
        return True, {"host": host, "port": port, "db": db, "user": user, "password": password}
    except Exception:
        return False, None

def tcp_check(host, port, timeout=5):
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def validate_mysql_live(host, port, user, password, db):
    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            charset="utf8mb4",
            autocommit=True
        )
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            cur.fetchone()
        conn.close()
        return True
    except Exception:
        return False

def main():
    results = []

    # Extracted from provided file content
    jdbc_url = "jdbc:mysql://121.40.48.98:3306/chiot?autoReconnect=true&useUnicode=true&characterEncoding=utf-8&zeroDateTimeBehavior=convertToNull"
    jdbc_user = "iotadmin"
    jdbc_pass = "uIkjy1huic"

    ch_jdbc_url = "jdbc:mysql://10.79.26.211:3306/chiot?autoReconnect=true&amp;useUnicode=true&amp;zeroDateTimeBehavior=convertToNull&characterEncoding=utf-8&noDatetimeStringSync=true"
    ch_jdbc_user = "test"
    ch_jdbc_pass = "test"

    # DB credential set 1
    ok1, info1 = validate_mysql_jdbc_url(jdbc_url)
    if ok1 and info1 and not is_placeholder(jdbc_user) and not is_placeholder(jdbc_pass):
        live1 = validate_mysql_live(info1["host"], info1["port"], jdbc_user, jdbc_pass, info1["db"])
        results.append("[VALID]" if live1 else "[INVALID]")

    # DB credential set 2
    ok2, info2 = validate_mysql_jdbc_url(ch_jdbc_url)
    if ok2 and info2 and not is_placeholder(ch_jdbc_user) and not is_placeholder(ch_jdbc_pass):
        live2 = validate_mysql_live(info2["host"], info2["port"], ch_jdbc_user, ch_jdbc_pass, info2["db"])
        results.append("[VALID]" if live2 else "[INVALID]")

    # Generic secret checks for password fields (as non-placeholder/non-empty policy)
    for v in [jdbc_pass, ch_jdbc_pass]:
        if len(v.strip()) >= 8 and not is_placeholder(v):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")