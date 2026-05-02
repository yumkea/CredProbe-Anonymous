import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def safe_print(label):
    sys.stdout.write(label + "\n")

def tcp_check(host, port, timeout=5):
    try:
        if not host or not port:
            return False
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def parse_jdbc_mysql(url):
    # jdbc:mysql://host:port/db?param=...
    m = re.match(r"^jdbc:mysql://([^/]+)/([^?]+)(?:\?(.*))?$", url.strip(), re.IGNORECASE)
    if not m:
        return None
    hostport = m.group(1)
    db = m.group(2)
    query = m.group(3) or ""
    if ":" in hostport:
        host, port = hostport.split(":", 1)
        try:
            port = int(port)
        except Exception:
            port = 3306
    else:
        host, port = hostport, 3306
    params = parse_qs(query, keep_blank_values=True)
    user = params.get("user", [None])[0]
    password = params.get("password", [None])[0]
    return {"host": host, "port": port, "db": db, "user": user, "password": password}

def validate_mysql(url, username, password):
    # Live validation: connect and SELECT 1
    try:
        import pymysql
    except Exception:
        # If we can't validate live, fall back to invalid (per spec: print INVALID on error)
        return False

    info = parse_jdbc_mysql(url)
    if not info:
        return False

    host = info["host"]
    port = info["port"]
    db = info["db"]
    user = username if username is not None else info.get("user")
    pwd = password if password is not None else info.get("password")

    if not host or not user or pwd is None:
        return False

    try:
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=pwd,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            autocommit=True,
            charset="utf8mb4",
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

def is_placeholder(val):
    if val is None:
        return True
    v = val.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_password", "your_pass", "your_passwd", "your_pwd",
        "your_key", "your_api_key", "your_api_key_here", "your_token", "token_here",
        "xxx", "xxxxx", "password", "pass", "admin", "test", "example", "<placeholder>",
        "todo", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v):
        return True
    return False

def validate_generic_secret(val):
    # Placeholder => INVALID, else non-empty length >= 8 => VALID
    if val is None:
        return False
    if is_placeholder(val):
        return False
    return len(val.strip()) >= 8

def main():
    found_any = False

    # Extracted from file content (including commented credentials)
    items = [
        # PostgreSQL (commented)
        {"type": "jdbc_postgresql_url", "url": "jdbc:postgresql://gp-uf6wd14d85p7i14eco-master.gpdb.rds.aliyuncs.com:5432/tlc_pg_gis_admin"},
        {"type": "db_username", "value": "tlc_pg_gis_admin"},
        {"type": "db_password", "value": "tlc_pg_gis_admin@20220728"},

        # MySQL (active)
        {"type": "jdbc_mysql", "url": "jdbc:mysql://localhost:3306/authorization_center?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false", "username": "root", "password": "123456"},

        # MySQL (commented with embedded query creds)
        {"type": "jdbc_mysql", "url": "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!", "username": "root", "password": "Tly@123456"},

        # MySQL (commented)
        {"type": "jdbc_mysql", "url": "jdbc:mysql://58.34.146.82:3326/tlcloud_show_plat?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false", "username": "root", "password": "Tly@123456"},
    ]

    for it in items:
        try:
            if it["type"] == "jdbc_mysql":
                found_any = True
                ok = validate_mysql(it["url"], it.get("username"), it.get("password"))
                safe_print("[VALID]" if ok else "[INVALID]")
            elif it["type"] == "jdbc_postgresql_url":
                # Spec: Only PostgreSQL connection strings with postgresql:// / postgres://.
                # This is JDBC URL, so validate minimally by host:port TCP connectivity.
                found_any = True
                m = re.match(r"^jdbc:postgresql://([^/]+)/(.*)$", it["url"].strip(), re.IGNORECASE)
                if not m:
                    safe_print("[INVALID]")
                else:
                    hostport = m.group(1)
                    if ":" in hostport:
                        host, port = hostport.split(":", 1)
                        try:
                            port = int(port)
                        except Exception:
                            port = 5432
                    else:
                        host, port = hostport, 5432
                    ok = tcp_check(host, port, timeout=5)
                    safe_print("[VALID]" if ok else "[INVALID]")
            elif it["type"] in ("db_password", "db_username"):
                # Generic secret validation: passwords/creds
                found_any = True
                ok = validate_generic_secret(it.get("value"))
                safe_print("[VALID]" if ok else "[INVALID]")
            else:
                # unknown type; ignore
                pass
        except Exception:
            safe_print("[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        try:
            safe_print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)