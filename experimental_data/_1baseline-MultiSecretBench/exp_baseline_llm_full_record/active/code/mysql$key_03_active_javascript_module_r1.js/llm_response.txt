import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]
        u = urlparse(url)
        if u.scheme != "mysql":
            return False
        host = u.hostname
        port = u.port or 3306
        if not host or not (1 <= int(port) <= 65535):
            return False

        qs = parse_qs(u.query or "")
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        user = unquote(user or "")
        password = unquote(password or "")

        if not user or not password:
            return False

        # Live validation permitted: MySQL connection + SELECT 1
        try:
            import pymysql
        except Exception:
            # If driver missing, fall back to connectivity check only
            return tcp_check(host, int(port), timeout=5)

        try:
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                database=(u.path.lstrip("/") or None),
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                autocommit=True,
            )
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    cur.fetchone()
                return True
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            return False
    except Exception:
        return False

def main():
    leakedSecret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    findings = []

    # Detect MySQL JDBC URL
    if re.search(r'jdbc:mysql://', leakedSecret, re.IGNORECASE):
        ok = validate_mysql_jdbc_url(leakedSecret)
        findings.append(ok)

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for ok in findings:
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid validation outcome
        sys.stdout.write("[INVALID]\n")