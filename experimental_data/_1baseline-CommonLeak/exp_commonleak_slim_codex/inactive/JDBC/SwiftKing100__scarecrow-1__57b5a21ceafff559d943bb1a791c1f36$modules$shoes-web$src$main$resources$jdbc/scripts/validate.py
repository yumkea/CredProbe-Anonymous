import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "test123", "password", "secret", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_generic_secret(v: str) -> str:
    if not v or is_placeholder(v) or len(v.strip()) < 8:
        return "[INVALID]"
    return "[VALID]"

def validate_mysql_jdbc_url(url: str) -> str:
    try:
        if not url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        inner = url[len("jdbc:"):]
        parsed = urlparse(inner)
        host = parsed.hostname
        port = parsed.port or 3306
        if not host:
            return "[INVALID]"
        qs = parse_qs(parsed.query)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        if not user or not password:
            return "[INVALID]"
        sock = socket.create_connection((host, port), timeout=5)
        sock.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    results = []
    try:
        mysql_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
        jdbc_username = "scarecrow"
        jdbc_password = "@3$#@^`)8jL_%~4#*B}#!~"

        results.append(validate_mysql_jdbc_url(mysql_url))
        results.append(validate_generic_secret(jdbc_username))
        results.append(validate_generic_secret(jdbc_password))

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    print("[INVALID]")
                else:
                    print(r)
    except Exception:
        print("[INVALID]")