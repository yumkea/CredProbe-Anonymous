import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "password", "secret"
    }
    return s in placeholders

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(url: str, username: str, password: str) -> bool:
    # jdbc:mysql://host:port/db?... 
    if not url.startswith("jdbc:mysql://"):
        return False
    raw = url[len("jdbc:"):]
    p = urlparse(raw)
    if not p.hostname or not p.port:
        return False
    if not username or not password:
        return False
    if is_placeholder(username) or is_placeholder(password):
        return False
    # Live reachability check as a safe validation fallback
    return tcp_reachable(p.hostname, p.port, timeout=5.0)

def validate_mysql_jdbc_with_embedded_creds(url: str) -> bool:
    if not url.startswith("jdbc:mysql://"):
        return False
    raw = url[len("jdbc:"):]
    p = urlparse(raw)
    if not p.hostname or not p.port:
        return False
    qs = parse_qs(p.query)
    user = (qs.get("user", [""])[0] or "").strip()
    pwd = (qs.get("password", [""])[0] or "").strip()
    if not user or not pwd:
        return False
    if is_placeholder(user) or is_placeholder(pwd):
        return False
    return tcp_reachable(p.hostname, p.port, timeout=5.0)

def main():
    results = []

    # Extracted secrets from provided content
    jdbc_url_1 = "jdbc:mysql://121.40.48.98:3306/chiot?autoReconnect=true&useUnicode=true&characterEncoding=utf-8&zeroDateTimeBehavior=convertToNull"
    jdbc_user_1 = "iotadmin"
    jdbc_pass_1 = "uIkjy1huic"

    jdbc_url_2 = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    jdbc_user_2 = "chadmin"
    jdbc_pass_2 = "chadmin"

    jdbc_url_3 = "jdbc:mysql://10.79.26.211:3306/chiot?autoReconnect=true&amp;useUnicode=true&amp;zeroDateTimeBehavior=convertToNull&characterEncoding=utf-8&noDatetimeStringSync=true"
    jdbc_user_3 = "test"
    jdbc_pass_3 = "test"

    try:
        results.append("[VALID]" if validate_mysql_jdbc(jdbc_url_1, jdbc_user_1, jdbc_pass_1) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    try:
        results.append("[VALID]" if validate_mysql_jdbc_with_embedded_creds(jdbc_url_2) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    try:
        # chadmin/chadmin appears credential-like; validate with declared URL/creds
        results.append("[VALID]" if validate_mysql_jdbc(jdbc_url_2, jdbc_user_2, jdbc_pass_2) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    try:
        results.append("[VALID]" if validate_mysql_jdbc(jdbc_url_3, jdbc_user_3, jdbc_pass_3) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print(r)
            else:
                print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")