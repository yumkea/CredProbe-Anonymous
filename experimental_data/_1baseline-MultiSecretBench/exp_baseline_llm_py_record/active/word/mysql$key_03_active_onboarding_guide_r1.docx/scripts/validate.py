import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

import pymysql


def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mysql_jdbc_url(jdbc_url, timeout=5):
    # Expect: jdbc:mysql://host:port/db?user=...&password=...
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False

        url = jdbc_url[len("jdbc:"):]
        u = urlparse(url)

        if u.scheme != "mysql":
            return False

        host = u.hostname
        port = u.port or 3306
        db = (u.path or "").lstrip("/") or None
        qs = parse_qs(u.query or "")

        user = qs.get("user", [None])[0]
        password = qs.get("password", [None])[0]

        if user is None or password is None or not host or not db:
            return False

        user = unquote(user)
        password = unquote(password)

        # Live validation: connect and SELECT 1
        conn = None
        try:
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                database=db,
                connect_timeout=timeout,
                read_timeout=timeout,
                write_timeout=timeout,
                charset="utf8mb4",
                autocommit=True,
            )
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False


def main():
    # Embedded extracted value (no file I/O)
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

    found_any = False
    outputs = []

    # Detect MySQL JDBC URL in provided text by directly using the extracted credential
    if mysql_jdbc and re.match(r"^jdbc:mysql://", mysql_jdbc):
        found_any = True
        try:
            if validate_mysql_jdbc_url(mysql_jdbc, timeout=5):
                outputs.append("[VALID]")
            else:
                # If DB isn't reachable, still mark invalid since we couldn't verify usability
                # (preference: require actual connection for DB strings)
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID per discovered item isn't possible here, so be conservative.
        # If we reach here, treat as no validated items and avoid pipeline [ERROR].
        print("[INVALID]")
        sys.exit(0)