import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your_token_here", "yourtoken", "todo", "tbd", "xxx", "placeholder",
        "<placeholder>", "example", "test", "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*]{4,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        s = jdbc_url.strip().strip('"').strip("'")
        if not s.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = s[len("jdbc:"):]  # mysql://...
        parsed = urlparse(url)
        if parsed.scheme.lower() != "mysql":
            return "[INVALID]"
        host = parsed.hostname
        port = parsed.port or 3306
        if not host:
            return "[INVALID]"

        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()

        if not user or not password:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"

        return "[VALID]" if tcp_check(host, int(port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    if leaked_secret and leaked_secret.strip():
        results.append(validate_mysql_jdbc_url(leaked_secret))

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                r = "[INVALID]"
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")