import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key_here", "your_password", "your_pass", "yourtoken",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test", "sample", "password"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v or "changeme" in v or "placeholder" in v:
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> bool:
    u = jdbc_url.strip()
    if not u.lower().startswith("jdbc:mysql://"):
        return False
    rest = u[len("jdbc:"):]
    parsed = urlparse(rest)
    host = parsed.hostname
    port = parsed.port or 3306
    if not host:
        return False
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_generic_secret(val: str) -> bool:
    v = val.strip()
    if len(v) < 8:
        return False
    if is_placeholder(v):
        return False
    if re.fullmatch(r"[*xX_ -]+", v):
        return False
    return True

def main():
    found = 0
    outputs = []

    # Extracted from file content
    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    username = "scarecrow"
    password = "@3$#@^`)8jL_%~4#*B}#!~"

    # Validate JDBC MySQL URL (TCP reachability)
    found += 1
    outputs.append("[VALID]" if validate_mysql_jdbc_url(jdbc_url) else "[INVALID]")

    # Validate username (generic secret-like: non-placeholder and non-empty)
    found += 1
    outputs.append("[VALID]" if validate_generic_secret(username) else "[INVALID]")

    # Validate password (generic secret)
    found += 1
    outputs.append("[VALID]" if validate_generic_secret(password) else "[INVALID]")

    # Also detect user/password in JDBC query parameters and validate format (no network)
    try:
        rest = jdbc_url.strip()
        if rest.lower().startswith("jdbc:mysql://"):
            parsed = urlparse(rest[len("jdbc:"):])
            qs = parse_qs(parsed.query)
            q_user = unquote(qs.get("user", [""])[0])
            q_pass = unquote(qs.get("password", [""])[0])
            if q_user:
                found += 1
                outputs.append("[VALID]" if validate_generic_secret(q_user) else "[INVALID]")
            if q_pass:
                found += 1
                outputs.append("[VALID]" if validate_generic_secret(q_pass) else "[INVALID]")
    except Exception:
        # Must not crash; treat as invalid detection only if we were attempting to validate extracted items.
        pass

    if found == 0:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")