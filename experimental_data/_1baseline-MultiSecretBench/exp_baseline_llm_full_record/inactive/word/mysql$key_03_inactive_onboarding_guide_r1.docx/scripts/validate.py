import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

CANDIDATES = [
    "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
]

PLACEHOLDERS = {
    "changeme", "change_me", "your_password", "your_pass", "your_key", "your_api_key", "your_api_key_here",
    "your_token", "your_secret", "example", "example_key", "test", "test_key", "todo", "xxx", "xxxx",
    "<placeholder>", "placeholder", "dummy"
}

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    if not s:
        return True
    s2 = re.sub(r"[\s\-_]+", "", s)
    if s in PLACEHOLDERS or s2 in PLACEHOLDERS:
        return True
    if s in {"password", "pass", "secret", "token", "apikey", "api_key"}:
        return True
    if "your" in s and ("key" in s or "token" in s or "secret" in s or "pass" in s):
        return True
    return False

def validate_mysql_jdbc(jdbc_url: str) -> bool:
    # Parse basic JDBC MySQL URL; validate by TCP connectivity only (live network check, no auth).
    if not jdbc_url.lower().startswith("jdbc:mysql://"):
        return False
    raw = jdbc_url[len("jdbc:"):]
    u = urlparse(raw)
    if u.scheme != "mysql" or not u.hostname:
        return False
    host = u.hostname
    port = u.port or 3306
    qs = parse_qs(u.query or "")
    user = (qs.get("user", [""]) or [""])[0]
    password = (qs.get("password", [""]) or [""])[0]
    user = unquote(user)
    password = unquote(password)

    # Minimal sanity checks for embedded creds
    if not user or not password or is_placeholder(user) or is_placeholder(password) or len(password) < 8:
        return False

    try:
        with socket.create_connection((host, int(port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    results = []
    for s in CANDIDATES:
        try:
            if s.lower().startswith("jdbc:mysql://"):
                ok = validate_mysql_jdbc(s)
                results.append("[VALID]" if ok else "[INVALID]")
        except Exception:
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