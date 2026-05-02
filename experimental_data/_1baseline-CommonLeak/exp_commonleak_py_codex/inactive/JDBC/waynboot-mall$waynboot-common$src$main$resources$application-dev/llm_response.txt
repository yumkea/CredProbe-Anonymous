import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "", "xxx", "xxxx", "xxxxx", "your_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "null", "none"
    }
    return s in placeholders

def validate_mysql_jdbc_url(url: str) -> bool:
    m = re.match(r"^jdbc:mysql://([^:/?]+)(?::(\d+))?/([^?]+)\?(.*)$", url.strip())
    if not m:
        return False
    host = m.group(1)
    port = int(m.group(2) or 3306)
    qs = parse_qs(m.group(4))
    user = (qs.get("user") or [""])[0]
    password = (qs.get("password") or [""])[0]
    if not host or not user or not password:
        return False
    try:
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def validate_generic_secret(v: str) -> bool:
    if is_placeholder(v):
        return False
    return len(v.strip()) >= 3

def validate_url_format(u: str) -> bool:
    if is_placeholder(u):
        return False
    try:
        p = urlparse(u.strip().strip('"'))
        return p.scheme in ("http", "https") and bool(p.netloc)
    except Exception:
        return False

def main():
    results = []

    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    results.append("[VALID]" if validate_mysql_jdbc_url(mysql_jdbc) else "[INVALID]")

    mysql_root_password = "123456"
    results.append("[VALID]" if validate_generic_secret(mysql_root_password) else "[INVALID]")

    rabbit_password = "guest"
    results.append("[VALID]" if validate_generic_secret(rabbit_password) else "[INVALID]")

    es_password = "123456"
    results.append("[VALID]" if validate_generic_secret(es_password) else "[INVALID]")

    epay_apiurl = "https://epay.beiyunzd.cn/"
    results.append("[VALID]" if validate_url_format(epay_apiurl) else "[INVALID]")

    notify_urls = ["xxxxx", "xxxxx", "xxxxx"]
    for n in notify_urls:
        results.append("[VALID]" if validate_url_format(n) else "[INVALID]")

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