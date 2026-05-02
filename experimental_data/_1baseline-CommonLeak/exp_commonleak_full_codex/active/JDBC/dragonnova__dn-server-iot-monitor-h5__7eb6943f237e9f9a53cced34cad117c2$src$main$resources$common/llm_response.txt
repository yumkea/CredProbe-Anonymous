import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "token", "apikey", "api_key"
    }
    return s in placeholders

def validate_mysql_jdbc(jdbc_url: str, username: str = None, password: str = None, timeout: float = 5.0) -> bool:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        raw = jdbc_url[len("jdbc:"):]
        raw = raw.replace("&amp;", "&")
        p = urlparse(raw)
        host = p.hostname
        port = p.port or 3306
        if not host:
            return False
        q = parse_qs(p.query)
        u = username if username is not None else (q.get("user", [None])[0])
        pw = password if password is not None else (q.get("password", [None])[0])

        if is_placeholder(u) or is_placeholder(pw):
            return False
        if u is None or pw is None or len(u.strip()) == 0 or len(pw.strip()) == 0:
            return False

        sock = socket.create_connection((host, port), timeout=timeout)
        try:
            return True
        finally:
            sock.close()
    except Exception:
        return False

def main():
    results = []

    entries = [
        ("jdbc:mysql://121.40.48.98:3306/chiot?autoReconnect=true&useUnicode=true&characterEncoding=utf-8&zeroDateTimeBehavior=convertToNull", "iotadmin", "uIkjy1huic"),
        ("jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!", "chadmin", "chadmin"),
        ("jdbc:mysql://10.79.26.211:3306/chiot?autoReconnect=true&amp;useUnicode=true&amp;zeroDateTimeBehavior=convertToNull&characterEncoding=utf-8&noDatetimeStringSync=true", "test", "test"),
    ]

    for url, user, pwd in entries:
        ok = validate_mysql_jdbc(url, user, pwd)
        results.append("[VALID]" if ok else "[INVALID]")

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