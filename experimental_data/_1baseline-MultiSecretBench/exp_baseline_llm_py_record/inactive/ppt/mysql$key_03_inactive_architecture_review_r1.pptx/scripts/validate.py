import re
import sys
from urllib.parse import urlparse, parse_qs

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your_password", "yourpass", "password", "pass", "secret", "token",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxxx", "<placeholder>"
    ]
    if v in placeholders:
        return True
    if "your_" in v and len(v) <= 64:
        return True
    if v.strip("*") in ("",):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # Live validation would require network and a MySQL server. Under constraints, perform strict parse checks only.
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    u = jdbc_url[len("jdbc:"):]
    try:
        p = urlparse(u)
    except Exception:
        return False
    if p.scheme != "mysql":
        return False
    if not p.hostname:
        return False
    if p.port is None:
        return False
    if not (1 <= int(p.port) <= 65535):
        return False
    if not p.path or p.path == "/":
        return False
    qs = parse_qs(p.query, keep_blank_values=True)
    user = (qs.get("user", [""])[0] or "").strip()
    pwd = (qs.get("password", [""])[0] or "").strip()
    if not user or not pwd:
        return False
    if is_placeholder(user) or is_placeholder(pwd):
        return False
    if len(pwd) < 8:
        return False
    return True

def main():
    found_any = False

    # Extracted from provided file content
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

    try:
        if mysql_jdbc and "jdbc:mysql://" in mysql_jdbc:
            found_any = True
            ok = validate_mysql_jdbc_url(mysql_jdbc)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash
        sys.stdout.write("[INVALID]\n")
        found_any = True

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must always exit 0 and not emit [ERROR]
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass