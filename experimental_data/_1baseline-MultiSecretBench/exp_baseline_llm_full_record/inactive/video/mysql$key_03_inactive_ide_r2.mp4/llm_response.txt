import re
import socket

LEAKED_SECRET = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

def parse_mysql_jdbc_url(url: str):
    m = re.match(r"^jdbc:mysql://([^/:?#]+)(?::(\d+))?/([^?]+)(?:\?(.*))?$", url.strip())
    if not m:
        return None
    host = m.group(1)
    port = int(m.group(2) or "3306")
    db = m.group(3)
    query = m.group(4) or ""
    params = {}
    if query:
        for part in query.split("&"):
            if not part:
                continue
            if "=" in part:
                k, v = part.split("=", 1)
                params[k] = v
            else:
                params[part] = ""
    user = params.get("user")
    password = params.get("password")
    return {"host": host, "port": port, "db": db, "user": user, "password": password}

def validate_mysql_jdbc(url: str) -> bool:
    info = parse_mysql_jdbc_url(url)
    if not info:
        return False
    if not info["host"] or not (1 <= info["port"] <= 65535) or not info["db"]:
        return False
    if not info["user"] or not info["password"]:
        return False

    try:
        import pymysql
        try:
            conn = pymysql.connect(
                host=info["host"],
                port=info["port"],
                user=info["user"],
                password=info["password"],
                database=info["db"],
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                ssl=None,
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
        try:
            with socket.create_connection((info["host"], info["port"]), timeout=5):
                return True
        except Exception:
            return False

def main():
    found_any = False
    try:
        if LEAKED_SECRET and "jdbc:mysql://" in LEAKED_SECRET:
            found_any = True
            ok = validate_mysql_jdbc(LEAKED_SECRET)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        if found_any:
            print("[INVALID]")
        else:
            print("[NOT_FOUND]")
        return

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, treat as invalid if we were to find secrets,
        # but since we can't know, safest is NOT_FOUND to keep exit code 0 and avoid leaking state.
        print("[NOT_FOUND]")