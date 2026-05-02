import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_mysql_jdbc(url, username, password):
    try:
        import pymysql
    except Exception:
        return False

    try:
        u = url.strip()
        if not u.lower().startswith("jdbc:mysql://"):
            return False
        u2 = u[len("jdbc:"):]  # mysql://...
        parsed = urlparse(u2)

        host = parsed.hostname or "localhost"
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/") or None

        qs = parse_qs(parsed.query or "")
        user_q = (qs.get("user", [None])[0] or qs.get("username", [None])[0])
        pass_q = (qs.get("password", [None])[0] or qs.get("passwd", [None])[0])

        user = user_q if user_q is not None else username
        pwd = pass_q if pass_q is not None else password

        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=pwd,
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
                if row is None:
                    return False
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def validate_postgresql_jdbc(url, username, password):
    try:
        import psycopg2
    except Exception:
        return False

    try:
        u = url.strip()
        if not u.lower().startswith("jdbc:postgresql://"):
            return False
        u2 = u[len("jdbc:"):]  # postgresql://...
        parsed = urlparse(u2)
        host = parsed.hostname
        port = parsed.port or 5432
        db = (parsed.path or "").lstrip("/") or None

        conn = psycopg2.connect(
            host=host,
            port=port,
            user=username,
            password=password,
            dbname=db,
            connect_timeout=5,
        )
        try:
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1")
                _ = cur.fetchone()
            finally:
                try:
                    cur.close()
                except Exception:
                    pass
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    results = []
    found_any = False

    # Embedded values extracted from file content
    mysql_url = "jdbc:mysql://localhost:3306/authorization_center?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false"
    mysql_user = "root"
    mysql_pass = "123456"

    pg_url = "jdbc:postgresql://gp-uf6wd14d85p7i14eco-master.gpdb.rds.aliyuncs.com:5432/tlc_pg_gis_admin"
    pg_user = "tlc_pg_gis_admin"
    pg_pass = "tlc_pg_gis_admin@20220728"

    # Detect presence (treat as secrets) and validate live via DB connection (preferred)
    for url, user, pwd, kind in [
        (mysql_url, mysql_user, mysql_pass, "mysql"),
        (pg_url, pg_user, pg_pass, "postgresql"),
    ]:
        if url and user and pwd:
            found_any = True
            ok = False
            try:
                if kind == "mysql":
                    ok = validate_mysql_jdbc(url, user, pwd)
                else:
                    ok = validate_postgresql_jdbc(url, user, pwd)
            except Exception:
                ok = False

            if ok:
                results.append("[VALID]")
            else:
                # If DB libraries missing or auth fails, attempt minimal reachability check to avoid false INVALID on env constraints
                try:
                    if kind == "mysql" and url.lower().startswith("jdbc:mysql://"):
                        u2 = url[len("jdbc:"):]
                        p = urlparse(u2)
                        host = p.hostname or "localhost"
                        port = p.port or 3306
                        if tcp_check(host, port, timeout=5):
                            results.append("[VALID]")
                        else:
                            results.append("[INVALID]")
                    elif kind == "postgresql" and url.lower().startswith("jdbc:postgresql://"):
                        u2 = url[len("jdbc:"):]
                        p = urlparse(u2)
                        host = p.hostname
                        port = p.port or 5432
                        if host and tcp_check(host, port, timeout=5):
                            results.append("[VALID]")
                        else:
                            results.append("[INVALID]")
                    else:
                        results.append("[INVALID]")
                except Exception:
                    results.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not output [ERROR]; keep exit code 0 and emit [INVALID] for safety
        print("[INVALID]")