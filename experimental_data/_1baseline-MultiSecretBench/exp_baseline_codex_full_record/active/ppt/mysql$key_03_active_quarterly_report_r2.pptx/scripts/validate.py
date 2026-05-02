import re
from urllib.parse import urlparse, parse_qs
import socket
import pymysql

def validate_mysql_jdbc(jdbc_url):
    try:
        m = re.match(r'^jdbc:mysql://([^/?]+)(/[^?]*)?(?:\?(.*))?$', jdbc_url.strip(), re.IGNORECASE)
        if not m:
            return "[INVALID]"
        hostport = m.group(1)
        path = m.group(2) or ""
        query = m.group(3) or ""

        if ":" in hostport:
            host, port_str = hostport.rsplit(":", 1)
            port = int(port_str)
        else:
            host = hostport
            port = 3306

        db = path.lstrip("/") if path else None
        params = parse_qs(query, keep_blank_values=True)
        user = (params.get("user") or params.get("username") or [None])[0]
        password = (params.get("password") or [None])[0]

        if not host or not user or password is None or not db:
            return "[INVALID]"

        # Live validation via actual MySQL connection and read-only query
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                if row and str(row[0]) == "1":
                    return "[VALID]"
                return "[INVALID]"
        finally:
            conn.close()
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = [
            ("mysql_jdbc", "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!")
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "mysql_jdbc":
                    print(validate_mysql_jdbc(value))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")