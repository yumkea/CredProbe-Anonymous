import re
import socket
from urllib.parse import urlparse, parse_qs

LEAKED_SECRET = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

def parse_jdbc_mysql(jdbc_url: str):
    if not jdbc_url.startswith("jdbc:mysql://"):
        return None
    url = jdbc_url[len("jdbc:"):]
    u = urlparse(url)
    if u.scheme != "mysql" or not u.hostname:
        return None
    qs = parse_qs(u.query or "")
    user = (qs.get("user") or [None])[0]
    password = (qs.get("password") or [None])[0]
    db = (u.path or "").lstrip("/") or None
    port = u.port or 3306
    return {"host": u.hostname, "port": port, "user": user, "password": password, "db": db}

def tcp_connectable(host: str, port: int, timeout: float = 5.0) -> bool:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.settimeout(timeout)
        s.connect((host, port))
        return True
    finally:
        try:
            s.close()
        except Exception:
            pass

def mysql_live_validate(host: str, port: int, user: str, password: str, db: str):
    try:
        import pymysql
    except Exception:
        return None  # can't validate via driver
    conn = None
    try:
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            charset="utf8mb4",
            autocommit=True,
        )
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            cur.fetchone()
        return True
    except Exception as e:
        msg = str(e).lower()
        # likely auth/permission issues
        if any(k in msg for k in ["access denied", "authentication", "denied", "password", "login", "not allowed", "unknown database"]):
            return False
        # network / other errors => invalid for usability
        return False
    finally:
        try:
            if conn is not None:
                conn.close()
        except Exception:
            pass

def main():
    found_any = False

    # Detect MySQL JDBC URL
    if "jdbc:mysql://" in LEAKED_SECRET:
        found_any = True
        try:
            info = parse_jdbc_mysql(LEAKED_SECRET)
            if not info or not info.get("user") or info.get("password") is None:
                print("[INVALID]")
            else:
                # Live validation: try actual MySQL auth if possible; else TCP reachability
                res = mysql_live_validate(info["host"], info["port"], info["user"], info["password"], info["db"])
                if res is True:
                    print("[VALID]")
                elif res is False:
                    print("[INVALID]")
                else:
                    # fallback to TCP check only
                    try:
                        ok = tcp_connectable(info["host"], int(info["port"]), timeout=5.0)
                        print("[VALID]" if ok else "[INVALID]")
                    except Exception:
                        print("[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if anything unexpected happens, mark invalid (single line)
        print("[INVALID]")