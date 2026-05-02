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
        "<placeholder>", "example", "test", "null", "none", "nil"
    }
    if low in placeholders:
        return True
    if "your_" in low or "placeholder" in low:
        return True
    return False

def validate_mysql_jdbc(jdbc_url: str) -> bool:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        u = jdbc_url[len("jdbc:"):]
        p = urlparse(u)
        if p.scheme != "mysql" or not p.hostname:
            return False
        q = parse_qs(p.query or "")
        user = (q.get("user") or [""])[0]
        pwd = (q.get("password") or [""])[0]
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        return True
    except Exception:
        return False

def validate_generic_secret(v: str) -> bool:
    if is_placeholder(v):
        return False
    s = v.strip().strip('"').strip("'")
    return len(s) >= 4

def validate_redis_host_port(host: str, port: int, timeout=2) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

if __name__ == "__main__":
    findings = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    findings.append(validate_mysql_jdbc(jdbc_url))

    findings.append(validate_generic_secret("123456"))  # master password
    findings.append(validate_generic_secret("guest"))   # rabbitmq password
    findings.append(validate_generic_secret("123456"))  # es password
    findings.append(validate_generic_secret("xxxxx"))   # wx notify-url
    findings.append(validate_generic_secret("xxxxx"))   # alipay notify-url

    # key fields explicitly present but empty -> invalid secrets
    findings.append(validate_generic_secret(""))  # wx api-v3key
    findings.append(validate_generic_secret(""))  # epay pid
    findings.append(validate_generic_secret(""))  # epay key

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")