import re
import socket
from urllib.parse import urlparse, parse_qs, unquote


def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def parse_jdbc_mysql(url):
    # jdbc:mysql://host:port/db?params
    m = re.match(r"^jdbc:mysql://([^/?#]+)(/[^?#]*)?(\?[^#]*)?$", url.strip(), re.IGNORECASE)
    if not m:
        return None
    hostport = m.group(1)
    path = m.group(2) or ""
    query = (m.group(3) or "")[1:] if m.group(3) else ""

    if ":" in hostport:
        host, port_s = hostport.rsplit(":", 1)
        try:
            port = int(port_s)
        except Exception:
            port = 3306
    else:
        host, port = hostport, 3306

    db = path.lstrip("/").split("/")[0] if path else ""
    params = {k: v[0] if v else "" for k, v in parse_qs(query, keep_blank_values=True).items()}
    user = params.get("user")
    pwd = params.get("password")
    return {"host": host, "port": port, "db": db, "user": user, "password": pwd}


def validate_generic_secret(value):
    v = (value or "").strip()
    if not v:
        return False
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key", "yourpassword",
        "your_password", "your-secret", "your_secret", "todo", "tbd", "<placeholder>",
        "placeholder", "example", "test", "xxx", "xxxx", "12345678"
    ]
    if any(p in low for p in placeholders):
        return False
    if len(v) < 6:
        return False
    return True


def main():
    # Extracted values from file content (hardcoded, no file I/O)
    findings = []

    # Active MySQL JDBC + credentials
    url_active = "jdbc:mysql://localhost:3306/authorization_center?serverTimezone=GMT%2B8&characterEncoding=utf-8&autoReconnect=true&failOverReadOnly=false&useSSL=false"
    user_active = "root"
    pass_active = "123456"
    findings.append(("mysql_jdbc", {"url": url_active, "user": user_active, "password": pass_active}))

    # Commented PostgreSQL JDBC + credentials (still secrets in file content)
    url_pg = "jdbc:postgresql://gp-uf6wd14d85p7i14eco-master.gpdb.rds.aliyuncs.com:5432/tlc_pg_gis_admin"
    user_pg = "tlc_pg_gis_admin"
    pass_pg = "tlc_pg_gis_admin@20220728"
    findings.append(("postgres_jdbc", {"url": url_pg, "user": user_pg, "password": pass_pg}))

    # Commented MySQL JDBC with embedded user/password in URL
    url_mysql2 = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    findings.append(("mysql_jdbc", {"url": url_mysql2, "user": None, "password": None}))

    # Commented MySQL credentials (separate)
    user_mysql_root = "root"
    pass_mysql_tly = "Tly@123456"
    findings.append(("mysql_creds", {"user": user_mysql_root, "password": pass_mysql_tly}))

    printed = 0

    for kind, data in findings:
        try:
            if kind == "mysql_jdbc":
                jdbc = parse_jdbc_mysql(data["url"])
                if not jdbc:
                    print("[INVALID]")
                    printed += 1
                    continue
                user = data.get("user") or jdbc.get("user")
                pwd = data.get("password") or jdbc.get("password")

                # Live validation: attempt MySQL connection if credentials available, else port check
                if user and pwd:
                    try:
                        import pymysql  # allowed third-party
                        conn = pymysql.connect(
                            host=jdbc["host"],
                            port=int(jdbc["port"]),
                            user=user,
                            password=pwd,
                            database=jdbc["db"] or None,
                            connect_timeout=5,
                            read_timeout=5,
                            write_timeout=5,
                            autocommit=True,
                        )
                        try:
                            with conn.cursor() as cur:
                                cur.execute("SELECT 1")
                                cur.fetchone()
                            print("[VALID]")
                        finally:
                            try:
                                conn.close()
                            except Exception:
                                pass
                    except Exception:
                        print("[INVALID]")
                else:
                    # If no credentials embedded, only validate reachability
                    ok = tcp_check(jdbc["host"], int(jdbc["port"]), timeout=5)
                    print("[VALID]" if ok else "[INVALID]")
                printed += 1

            elif kind == "postgres_jdbc":
                # jdbc:postgresql://host:port/db
                m = re.match(r"^jdbc:postgresql://([^/:?#]+)(?::(\d+))?/([^?#]+)", data["url"].strip(), re.IGNORECASE)
                if not m:
                    print("[INVALID]")
                    printed += 1
                    continue
                host = m.group(1)
                port = int(m.group(2) or 5432)
                db = m.group(3)

                try:
                    import psycopg2  # allowed third-party
                    conn = psycopg2.connect(
                        host=host,
                        port=port,
                        dbname=db,
                        user=data["user"],
                        password=data["password"],
                        connect_timeout=5,
                    )
                    try:
                        cur = conn.cursor()
                        cur.execute("SELECT 1")
                        cur.fetchone()
                        cur.close()
                        print("[VALID]")
                    finally:
                        try:
                            conn.close()
                        except Exception:
                            pass
                except Exception:
                    print("[INVALID]")
                printed += 1

            elif kind == "mysql_creds":
                # No host attached here; validate as generic secret (non-placeholder and reasonable)
                ok = validate_generic_secret(data.get("password", ""))
                print("[VALID]" if ok else "[INVALID]")
                printed += 1

            else:
                print("[INVALID]")
                printed += 1

        except Exception:
            print("[INVALID]")
            printed += 1

    if printed == 0:
        print("[NOT_FOUND]")


if __name__ == "__main__":
    main()