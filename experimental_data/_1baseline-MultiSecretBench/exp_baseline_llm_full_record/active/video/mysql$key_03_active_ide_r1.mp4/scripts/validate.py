import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s is not None:
                s.close()
        except Exception:
            pass

def parse_jdbc_mysql_url(jdbc_url: str):
    if not jdbc_url.startswith("jdbc:mysql://"):
        return None
    u = jdbc_url[len("jdbc:"):]
    p = urlparse(u)
    if p.scheme != "mysql":
        return None
    host = p.hostname
    port = p.port or 3306
    db = p.path.lstrip("/") if p.path else ""
    qs = parse_qs(p.query or "")
    user = (qs.get("user", [""]) or [""])[0]
    password = (qs.get("password", [""]) or [""])[0]
    if not host or not db or not user or not password:
        return None
    return host, port, db, user, password

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    parsed = parse_jdbc_mysql_url(jdbc_url)
    if not parsed:
        return False
    host, port, db, user, password = parsed
    if not (1 <= port <= 65535):
        return False
    if not re.fullmatch(r"[A-Za-z0-9_]+", db):
        return False
    if not user or not password:
        return False
    return tcp_check(host, port, timeout=5.0)

def main():
    try:
        findings = []
        leaked = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
        findings.append(("mysql_jdbc_url", leaked))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "mysql_jdbc_url":
                ok = validate_mysql_jdbc_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()