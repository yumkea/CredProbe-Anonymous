import re
import sys
from urllib.parse import urlparse, parse_qs, unquote

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your-password", "your_password", "password", "pass", "secret", "token",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>",
        "placeholder", "none", "null", "nil"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_mysql_jdbc_url(url: str) -> bool:
    # Format + credential presence checks only; no DB connection per constraints (no mysql connector allowed for JDBC).
    if not isinstance(url, str) or not url:
        return False
    u = url.strip().strip('"').strip("'")
    if not u.lower().startswith("jdbc:mysql://"):
        return False
    rest = u[len("jdbc:"):]
    parsed = urlparse(rest)
    if parsed.scheme.lower() != "mysql":
        return False
    if not parsed.hostname:
        return False
    port = parsed.port
    if port is None:
        port = 3306
    if not (1 <= int(port) <= 65535):
        return False
    if not parsed.path or parsed.path == "/":
        return False
    qs = parse_qs(parsed.query, keep_blank_values=True)
    user = qs.get("user", [""])[0]
    pwd = qs.get("password", [""])[0]
    user = unquote(user).strip()
    pwd = unquote(pwd).strip()
    if not user or not pwd:
        return False
    if is_placeholder(user) or is_placeholder(pwd):
        return False
    if len(pwd) < 8:
        return False
    return True

def main():
    # Embedded extracted value(s) from provided file content
    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

    findings = []
    try:
        if leaked_secret and "jdbc:mysql://" in leaked_secret.lower():
            findings.append(("mysql_jdbc_url", leaked_secret))
    except Exception:
        findings = []

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "mysql_jdbc_url":
                ok = validate_mysql_jdbc_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline will mark [ERROR] otherwise.
        print("[INVALID]")
        sys.exit(0)