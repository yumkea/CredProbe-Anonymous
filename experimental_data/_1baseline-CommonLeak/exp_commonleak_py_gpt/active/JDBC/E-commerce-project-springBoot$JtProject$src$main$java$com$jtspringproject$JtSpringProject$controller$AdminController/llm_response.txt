import re
import socket
from urllib.parse import urlparse, parse_qs

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False
        u = urlparse(jdbc_url[len("jdbc:"):])
        host = u.hostname
        port = u.port or 3306
        if not host:
            return False
        # Live-ish validation per constraints: TCP reachability check (no MySQL driver for JDBC URL here)
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def validate_generic_secret_value(value):
    try:
        v = value.strip()
        if len(v) < 8:
            return False
        low = v.lower()
        placeholders = [
            "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
            "yourpassword", "your_password", "todo", "<placeholder>", "placeholder",
            "example", "test", "xxx", "xxxx", "password", "secret"
        ]
        if low in placeholders:
            return False
        if re.fullmatch(r"x+|y+|t+|a+|b+|0+|1+", low):
            return False
        return True
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Extracted from file content (hardcoded, no file I/O):
    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    user_param = "testuser"
    pass_param = "TestPass123!"
    # Also present as separate args in getConnection:
    user_arg = "root"
    pass_arg = ""

    # Validate JDBC MySQL URL via TCP connectivity check to host:port
    found_any = True
    try:
        outputs.append("[VALID]" if validate_mysql_jdbc_url(jdbc_url) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    # Validate embedded user/password in JDBC URL as generic secret checks (format only)
    found_any = True
    try:
        outputs.append("[VALID]" if validate_generic_secret_value(user_param) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    found_any = True
    try:
        outputs.append("[VALID]" if validate_generic_secret_value(pass_param) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    # Validate separate credentials used in code ("root", "")
    found_any = True
    try:
        outputs.append("[VALID]" if validate_generic_secret_value(user_arg) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    found_any = True
    try:
        # empty password -> invalid
        outputs.append("[VALID]" if validate_generic_secret_value(pass_arg) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")
        return

    for o in outputs:
        safe_print(o)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not print [ERROR]; exit code must be 0, so print [INVALID]
        safe_print("[INVALID]")