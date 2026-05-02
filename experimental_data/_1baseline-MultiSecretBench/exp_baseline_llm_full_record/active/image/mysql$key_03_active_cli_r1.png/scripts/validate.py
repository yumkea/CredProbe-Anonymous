import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
    "todo", "tbd", "xxx", "xxxx", "example", "test", "<placeholder>", "placeholder",
    "password", "pass", "secret", "token", "key"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'")
    if not v:
        return True
    lv = v.lower()
    if lv in PLACEHOLDERS:
        return True
    if "your_" in lv and ("key" in lv or "token" in lv or "secret" in lv or "password" in lv):
        return True
    if lv.startswith("example") or lv.endswith("example"):
        return True
    if lv in {"null", "none", "nil"}:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    if not host or not port:
        return False
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(url: str) -> bool:
    # Live validation: reachability check to host:port (no DB write)
    # Additionally verify credentials are non-placeholder.
    try:
        if not url or not isinstance(url, str):
            return False
        u = url.strip()
        if not u.lower().startswith("jdbc:mysql://"):
            return False

        parsed = urlparse(u[len("jdbc:"):])  # parse as mysql://...
        host = parsed.hostname
        port = parsed.port or 3306

        qs = parse_qs(parsed.query or "")
        user = unquote((qs.get("user", [""]) or [""])[0])
        password = unquote((qs.get("password", [""]) or [""])[0])

        if is_placeholder(user) or is_placeholder(password):
            return False

        return tcp_check(host, port, timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    # Extracted from provided file content (hardcoded; no file I/O):
    leaked_mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

    # Detect MySQL JDBC URL
    if re.search(r"\bjdbc:mysql://", leaked_mysql_jdbc, flags=re.IGNORECASE):
        found.append(("mysql_jdbc", leaked_mysql_jdbc))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, output INVALID lines conservatively.
        # With unknown count, emit single INVALID.
        print("[INVALID]")