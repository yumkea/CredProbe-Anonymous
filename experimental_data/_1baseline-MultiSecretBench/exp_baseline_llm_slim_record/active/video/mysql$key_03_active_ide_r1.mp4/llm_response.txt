import re
import socket
from urllib.parse import urlparse, parse_qs

LEAKED_SECRET = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_mysql_jdbc(jdbc_url: str) -> str:
    try:
        if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"

        u = jdbc_url[len("jdbc:"):]
        pu = urlparse(u)
        if pu.scheme != "mysql":
            return "[INVALID]"
        if not pu.hostname or not pu.path or pu.path == "/":
            return "[INVALID]"

        port = pu.port if pu.port else 3306
        qs = parse_qs(pu.query or "")
        user = (qs.get("user", [""]) or [""])[0]
        password = (qs.get("password", [""]) or [""])[0]

        if not user or not password:
            return "[INVALID]"

        # Live validation (reachability). Prefer not to attempt auth handshakes.
        return "[VALID]" if tcp_check(pu.hostname, int(port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main() -> None:
    found = []

    # Detect MySQL JDBC URL
    if re.search(r"\bjdbc:mysql://[^\s'\"<>]+", LEAKED_SECRET):
        found.append(("mysql_jdbc", LEAKED_SECRET))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        if kind == "mysql_jdbc":
            print(validate_mysql_jdbc(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for the single expected item if something goes wrong.
        print("[INVALID]")