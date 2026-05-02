import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(url):
    try:
        m = re.match(r'^jdbc:mysql://([^/:?#]+)(?::(\d+))?/([^?]+)(?:\?(.*))?$', url.strip(), re.IGNORECASE)
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        query = m.group(4) or ""
        params = parse_qs(query, keep_blank_values=True)
        user = (params.get("user", [""])[0] or "").strip()
        password = (params.get("password", [""])[0] or "").strip()

        if user and password:
            # Try real MySQL auth if creds are present
            try:
                import pymysql
                conn = pymysql.connect(
                    host=host,
                    port=port,
                    user=user,
                    password=password,
                    database=m.group(3),
                    connect_timeout=5,
                    read_timeout=5,
                    write_timeout=5,
                    ssl_disabled=True,
                )
                try:
                    with conn.cursor() as cur:
                        cur.execute("SELECT 1")
                        cur.fetchone()
                    return True
                finally:
                    conn.close()
            except Exception:
                return False
        else:
            # No creds: fall back to connectivity check only
            return tcp_check(host, port, timeout=5)
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            "jdbc:mysql://219.223.206.186:3307/testd",
            "jdbc:mysql://219.223.206.186:3307/testdb?user=test&password=TestPass1234",
            "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!",
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                ok = validate_mysql_jdbc(item)
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")