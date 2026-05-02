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

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    u = urlparse(jdbc_url[len("jdbc:"):])
    if u.scheme != "mysql" or not u.hostname:
        return False
    port = int(u.port or 3306)
    qs = parse_qs(u.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    pwd = (qs.get("password", [""])[0] or "").strip()
    if not user or not pwd:
        return False
    if len(pwd) < 6:
        return False
    if re.fullmatch(r"(?i)(changeme|change_me|your_?password|your_?pass|your_?pwd|your_?key|your_?secret|your_?token|todo|tbd|xxx+|example|test|password|passw0rd|admin)\b.*", pwd or ""):
        return False
    return tcp_check(u.hostname, port, timeout=5.0)

def main():
    found = []

    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    found.append(("mysql_jdbc_url", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "mysql_jdbc_url":
                ok = validate_mysql_jdbc_url(value)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")