import re
import base64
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
        "xxx", "xxxx", "xxxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "null", "none", "nil", "na", "n/a"
    }
    if low in placeholders:
        return True
    if "placeholder" in low or "your_" in low:
        return True
    return False

def validate_mysql_jdbc(url: str) -> bool:
    try:
        m = re.match(r"^jdbc:mysql://([^:/?]+)(?::(\d+))?/([^?]+)\?(.*)$", url.strip())
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        query = m.group(4)
        qs = parse_qs(query, keep_blank_values=True)
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()
        if not host or not user or not pwd:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def validate_generic_secret(v: str) -> bool:
    s = (v or "").strip().strip('"').strip("'")
    if is_placeholder(s):
        return False
    return len(s) >= 8

def validate_local_service(host: str, port: int, username: str, password: str) -> bool:
    try:
        if is_placeholder(username) or is_placeholder(password):
            return False
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def validate_address_like(v: str) -> bool:
    if not v:
        return False
    kws = ["省", "市", "区", "县", "路", "街", "号", "大道", "栋", "单元", "室"]
    c = sum(1 for k in kws if k in v)
    return c >= 2

if __name__ == "__main__":
    results = []

    try:
        jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        results.append("[VALID]" if validate_mysql_jdbc(jdbc_url) else "[INVALID]")

        results.append("[VALID]" if validate_generic_secret("123456") else "[INVALID]")  # datasource master password
        results.append("[VALID]" if validate_local_service("127.0.0.1", 5672, "guest", "guest") else "[INVALID]")  # rabbitmq
        results.append("[VALID]" if validate_generic_secret("123456") else "[INVALID]")  # es password
        results.append("[INVALID]" if is_placeholder("xxxxx") else "[VALID]")  # notify-url placeholder
        results.append("[INVALID]" if is_placeholder("xxxxx") else "[VALID]")  # notify-url placeholder

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")