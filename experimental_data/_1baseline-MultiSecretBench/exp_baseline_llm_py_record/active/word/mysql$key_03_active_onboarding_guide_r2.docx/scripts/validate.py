import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]  # mysql://...
    u = urlparse(url)
    if u.scheme != "mysql" or not u.hostname:
        return False
    port = u.port or 3306
    qs = parse_qs(u.query or "")
    user = (qs.get("user") or [""])[0]
    password = (qs.get("password") or [""])[0]
    if not user or not password:
        return False

    # Live validation: TCP connectivity to MySQL port + minimal protocol handshake read
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((u.hostname, port))
        try:
            data = s.recv(64)
        except socket.timeout:
            data = b""
        # A MySQL server typically sends an initial handshake packet upon connect.
        return bool(data)
    finally:
        try:
            s.close()
        except Exception:
            pass

def main():
    found = []

    jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    # Detection: explicit JDBC MySQL URL with user+password
    if re.search(r"\bjdbc:mysql://", jdbc) and re.search(r"[?&]user=", jdbc) and re.search(r"[?&]password=", jdbc):
        found.append(("mysql_jdbc", jdbc))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, val in found:
        try:
            ok = validate_mysql_jdbc_url(val, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")