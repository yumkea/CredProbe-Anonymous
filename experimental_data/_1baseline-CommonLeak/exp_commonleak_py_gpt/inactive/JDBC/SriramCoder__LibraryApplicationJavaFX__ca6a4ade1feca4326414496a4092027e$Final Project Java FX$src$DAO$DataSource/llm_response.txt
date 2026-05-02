import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = {
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "yourpassword", "your_password", "password", "passwd", "pass", "pwd",
        "example", "test", "testing", "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder",
        "sample", "demo", "null", "none"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "pass" in v):
        return True
    return False

def validate_mysql_jdbc(jdbc_url: str, user: str, pw: str) -> bool:
    # Live validation: TCP reachability to MySQL host:port extracted from JDBC URL
    # (True = VALID, False = INVALID)
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    u = jdbc_url[len("jdbc:"):]
    parsed = urlparse(u)
    host = parsed.hostname
    port = parsed.port or 3306
    if not host:
        return False
    # basic sanity for credentials (non-placeholder, non-empty)
    if not user or not pw or is_placeholder(user) or is_placeholder(pw):
        # still allow reachability check; but credential placeholders should be invalid overall
        return False
    return tcp_check(host, port, timeout=5)

def validate_generic_secret(val: str) -> bool:
    if not val:
        return False
    if is_placeholder(val):
        return False
    if len(val.strip()) < 3:
        return False
    return True

def main():
    found = []

    # Extracted from provided file content (hardcoded, no file I/O)
    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    username = "fpuser"
    password = "510"

    # Validate MySQL JDBC credential (live via TCP connect)
    found.append(("mysql_jdbc", (jdbc_url, username, password)))

    # Validate embedded URL query credentials too (format/non-placeholder)
    # Avoid duplicating same secret pair; treat separately as additional findings in file.
    try:
        u = jdbc_url[len("jdbc:"):] if jdbc_url.startswith("jdbc:") else jdbc_url
        parsed = urlparse(u)
        q = parse_qs(parsed.query)
        q_user = unquote(q.get("user", [""])[0])
        q_pass = unquote(q.get("password", [""])[0])
        if q_user or q_pass:
            found.append(("url_user", q_user))
            found.append(("url_pass", q_pass))
    except Exception:
        # ignore parsing issues; no crash
        pass

    # Validate separate username/password fields (generic secret validation)
    found.append(("field_username", username))
    found.append(("field_password", password))

    if not found:
        print("[NOT_FOUND]")
        return

    # Execute validations and print one label per finding
    for kind, val in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc(val[0], val[1], val[2])
                print("[VALID]" if ok else "[INVALID]")
            elif kind in ("url_user", "url_pass", "field_username", "field_password"):
                ok = validate_generic_secret(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID to keep exit code 0
        try:
            print("[INVALID]")
        except Exception:
            pass