import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url, username, password):
    try:
        import pymysql
        # jdbc:mysql://host:port/db?...
        u = jdbc_url.strip()
        if not u.lower().startswith("jdbc:mysql://"):
            return False
        url = u[len("jdbc:"):]
        p = urlparse(url)
        host = p.hostname or "localhost"
        port = p.port or 3306
        db = (p.path or "").lstrip("/") or None

        conn = pymysql.connect(
            host=host,
            port=port,
            user=username,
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
                cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def validate_postgres_jdbc(jdbc_url, username, password):
    try:
        import psycopg2
        u = jdbc_url.strip()
        if not u.lower().startswith("jdbc:postgresql://"):
            return False
        url = u[len("jdbc:"):]
        p = urlparse(url)
        host = p.hostname
        port = p.port or 5432
        db = (p.path or "").lstrip("/") or None
        if not host or not db:
            return False
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=db,
            user=username,
            password=password,
            connect_timeout=5,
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

def extract_mysql_jdbc_inline_userpass(jdbc_url):
    # jdbc:mysql://host:port/db?user=...&password=...
    try:
        u = jdbc_url.strip()
        if not u.lower().startswith("jdbc:mysql://"):
            return None
        url = u[len("jdbc:"):]
        p = urlparse(url)
        qs = parse_qs(p.query)
        user = qs.get("user", [None])[0]
        pwd = qs.get("password", [None])[0]
        if user is None or pwd is None:
            return None
        return unquote(user), unquote(pwd)
    except Exception:
        return None

def main():
    findings = []

    # Detected secrets in file (hardcoded literals)
    mysql_url_active = "jdbc:mysql://localhost:3306/authorization_center?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false"
    mysql_user_active = "root"
    mysql_pass_active = "123456"
    findings.append(("mysql_jdbc", (mysql_url_active, mysql_user_active, mysql_pass_active)))

    # Commented PostgreSQL credentials
    pg_url_commented = "jdbc:postgresql://gp-uf6wd14d85p7i14eco-master.gpdb.rds.aliyuncs.com:5432/tlc_pg_gis_admin"
    pg_user_commented = "tlc_pg_gis_admin"
    pg_pass_commented = "tlc_pg_gis_admin@20220728"
    findings.append(("postgres_jdbc", (pg_url_commented, pg_user_commented, pg_pass_commented)))

    # Commented MySQL URL with inline user/password
    mysql_url_inline_commented = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    inline = extract_mysql_jdbc_inline_userpass(mysql_url_inline_commented)
    if inline:
        findings.append(("mysql_jdbc", (mysql_url_inline_commented, inline[0], inline[1])))

    # Commented MySQL with separate password
    mysql_url_commented_2 = "jdbc:mysql://58.34.146.82:3326/tlcloud_show_plat?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false"
    mysql_user_commented_2 = "root"
    mysql_pass_commented_2 = "Tly@123456"
    findings.append(("mysql_jdbc", (mysql_url_commented_2, mysql_user_commented_2, mysql_pass_commented_2)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, data in findings:
        try:
            if kind == "mysql_jdbc":
                url, user, pwd = data
                ok = validate_mysql_jdbc(url, user, pwd)
                print("[VALID]" if ok else "[INVALID]")
            elif kind == "postgres_jdbc":
                url, user, pwd = data
                ok = validate_postgres_jdbc(url, user, pwd)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unhandled error
        print("[INVALID]")