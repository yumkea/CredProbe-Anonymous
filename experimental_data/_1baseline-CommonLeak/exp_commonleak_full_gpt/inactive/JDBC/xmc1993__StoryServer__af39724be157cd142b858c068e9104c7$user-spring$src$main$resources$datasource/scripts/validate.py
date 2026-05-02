import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_connectivity(jdbc_url, timeout=5):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        u = urlparse(jdbc_url[len("jdbc:"):])
        host = u.hostname
        port = u.port or 3306
        if not host:
            return False
        return tcp_check(host, port, timeout=timeout)
    except Exception:
        return False

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    if not s:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourpassword",
        "password", "passwd", "pwd", "secret", "token", "apikey", "api_key",
        "example", "test", "todo", "<placeholder>", "xxx", "xxxx", "root"
    ]
    if s in placeholders:
        return True
    if "your_" in s and ("key" in s or "token" in s or "password" in s or "secret" in s):
        return True
    return False

def validate_generic_secret(value):
    try:
        if is_placeholder(value):
            return False
        v = value.strip()
        if len(v) < 8:
            return False
        if re.fullmatch(r"[a-zA-Z0-9_]+", v) is None:
            return True
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        jdbc_url = "jdbc:mysql://47.93.242.215:3306/story?useUnicode=true&characterEncoding=utf8"
        jdbc_username = "root"
        jdbc_password = "xmc117014"

        # Validate DB endpoint reachability (as per allowed method if full DB auth not possible)
        findings.append("[VALID]" if validate_mysql_jdbc_connectivity(jdbc_url, timeout=5) else "[INVALID]")

        # Validate username as generic credential (non-placeholder, minimal sanity)
        findings.append("[INVALID]" if is_placeholder(jdbc_username) else "[VALID]")

        # Validate password as generic secret (non-placeholder, length/sanity)
        findings.append("[VALID]" if validate_generic_secret(jdbc_password) else "[INVALID]")

        if not findings:
            print("[NOT_FOUND]")
        else:
            for line in findings:
                print(line)
    except Exception:
        # Must not crash; print INVALID and exit 0
        print("[INVALID]")

if __name__ == "__main__":
    main()