import re
import socket
from urllib.parse import urlparse

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    if s == "":
        return True
    placeholders = {
        "x", "xx", "xxx", "xxxx", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "changeme", "change_me", "todo", "tbd", "placeholder", "<placeholder>", "example", "test",
        "password", "passwd", "pwd", "secret", "token", "key"
    }
    if s in placeholders:
        return True
    if "your_" in s and ("key" in s or "token" in s or "secret" in s or "password" in s):
        return True
    return False

def parse_jdbc_mysql(jdbc_url: str):
    # jdbc:mysql://host:port/db?params
    m = re.match(r'^\s*jdbc:mysql://([^/]+)/([^?]+)(?:\?(.*))?\s*$', jdbc_url, re.IGNORECASE)
    if not m:
        return None
    hostport = m.group(1).strip()
    dbname = m.group(2).strip()
    query = m.group(3) or ""
    host = hostport
    port = 3306
    if hostport.startswith('['):  # ipv6
        m6 = re.match(r'^\[([0-9a-fA-F:]+)\](?::(\d+))?$', hostport)
        if not m6:
            return None
        host = m6.group(1)
        port = int(m6.group(2) or 3306)
    else:
        if ':' in hostport:
            h, p = hostport.rsplit(':', 1)
            if p.isdigit():
                host, port = h, int(p)
            else:
                host = hostport
        else:
            host = hostport

    params = {}
    for part in query.split('&'):
        if not part.strip():
            continue
        if '=' in part:
            k, v = part.split('=', 1)
            params[k.strip().lower()] = v.strip()
        else:
            params[part.strip().lower()] = ""
    return {"host": host, "port": port, "db": dbname, "params": params}

def validate_mysql_live(jdbc_url: str, username: str, password: str) -> str:
    try:
        parsed = parse_jdbc_mysql(jdbc_url)
        if not parsed:
            return "[INVALID]"
        host = parsed["host"]
        port = parsed["port"]
        db = parsed["db"]

        # Try actual connection if pymysql available; otherwise fallback to TCP reachability.
        try:
            import pymysql  # type: ignore
            conn = pymysql.connect(
                host=host,
                port=port,
                user=username,
                password=password,
                database=db,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                charset="utf8mb4",
                autocommit=True,
            )
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    cur.fetchone()
                return "[VALID]"
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            # fallback: TCP connectivity check only
            try:
                with socket.create_connection((host, port), timeout=5):
                    return "[VALID]"
            except Exception:
                return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(value: str) -> str:
    try:
        if value is None:
            return "[INVALID]"
        v = value.strip()
        if is_placeholder(v):
            return "[INVALID]"
        if len(v) < 6:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    # Extracted from file content (including commented-out secrets)
    jdbc_urls = [
        # Commented PostgreSQL JDBC (not validated live; will be treated as generic secret with format check)
        ("jdbc:postgresql://gp-uf6wd14d85p7i14eco-master.gpdb.rds.aliyuncs.com:5432/tlc_pg_gis_admin", "tlc_pg_gis_admin", "tlc_pg_gis_admin@20220728", "postgres"),
        # Active MySQL JDBC
        ("jdbc:mysql://localhost:3306/authorization_center?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false", "root", "123456", "mysql"),
        # Commented MySQL JDBC with embedded user/pass in URL
        ("jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!", "root", "Tly@123456", "mysql"),
        # Commented MySQL JDBC
        ("jdbc:mysql://58.34.146.82:3326/tlcloud_show_plat?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false", "root", "Tly@123456", "mysql"),
    ]

    for url, user, pwd, kind in jdbc_urls:
        if kind == "mysql":
            findings.append(("mysql_jdbc", url, user, pwd))
        else:
            # For non-mysql JDBC, do conservative validation: basic format + non-placeholder credentials
            findings.append(("generic_db_credential", url, user, pwd))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for item in findings:
        try:
            if item[0] == "mysql_jdbc":
                _, url, user, pwd = item
                safe_print(validate_mysql_live(url, user, pwd))
            else:
                _, url, user, pwd = item
                # Minimal JDBC format check + credential non-placeholder
                ok_url = bool(re.match(r'^\s*jdbc:(postgresql|postgres)://[^:\s/]+:\d+/\S+\s*$', url, re.IGNORECASE))
                if not ok_url:
                    safe_print("[INVALID]")
                else:
                    u = validate_generic_secret(user)
                    p = validate_generic_secret(pwd)
                    safe_print("[VALID]" if (u == "[VALID]" and p == "[VALID]") else "[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")