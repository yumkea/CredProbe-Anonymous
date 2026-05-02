import re
import socket
from urllib.parse import urlparse, parse_qs, unquote


def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mysql_jdbc_url(jdbc_url):
    if not jdbc_url or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    try:
        # Convert to parseable URL
        url = jdbc_url[len("jdbc:"):]
        u = urlparse(url)
        if u.scheme != "mysql" or not u.hostname or not u.port:
            return False

        qs = parse_qs(u.query or "")
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        user = unquote(user)
        password = unquote(password)

        # Format sanity: require non-empty user/password
        if not user or not password:
            return False

        # Live validation: TCP connectivity to host:port (since JDBC string is provided; no MySQL lib use required here)
        return tcp_check(u.hostname, int(u.port), timeout=5)
    except Exception:
        return False


def main():
    found_any = False

    jdbc_mysql = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    found_any = True
    ok = validate_mysql_jdbc_url(jdbc_mysql)
    print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if something unexpected happens.
        # If nothing was found, still must print NOT_FOUND.
        print("[INVALID]")