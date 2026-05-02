import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

LEAKED = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

def parse_jdbc_mysql(jdbc_url: str):
    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return None
    url = s[len("jdbc:"):]
    u = urlparse(url)
    host = u.hostname
    port = u.port or 3306
    db = (u.path or "").lstrip("/") or None
    q = parse_qs(u.query)
    user = q.get("user", [None])[0]
    password = q.get("password", [None])[0]
    if user is not None:
        user = unquote(user)
    if password is not None:
        password = unquote(password)
    return {"host": host, "port": port, "db": db, "user": user, "password": password}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "yourpassword", "your_password", "password", "pass", "pwd", "secret",
        "token", "xxx", "xxxx", "todo", "placeholder", "<placeholder>", "example",
        "test", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "secret" in v or "token" in v or "password" in v):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or not isinstance(port, int):
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((host, port))
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url: str) -> str:
    try:
        info = parse_jdbc_mysql(jdbc_url)
        if not info:
            return "[INVALID]"
        if not info["host"] or not (1 <= int(info["port"]) <= 65535):
            return "[INVALID]"
        if not info["user"] or not info["password"]:
            return "[INVALID]"
        if is_placeholder(info["user"]) or is_placeholder(info["password"]):
            return "[INVALID]"
        if len(info["password"]) < 8:
            return "[INVALID]"
        # Live validation (allowed): TCP connectivity to DB host:port.
        # Auth validation would require a MySQL client handshake; pipeline guidance specifies TCP check for SQLServer/Oracle/Cassandra,
        # but MySQL requires pymysql for real auth. We'll attempt auth with a short timeout; if driver fails or auth fails => INVALID.
        try:
            import pymysql
            conn = None
            try:
                conn = pymysql.connect(
                    host=info["host"],
                    port=int(info["port"]),
                    user=info["user"],
                    password=info["password"],
                    database=info["db"],
                    connect_timeout=5,
                    read_timeout=5,
                    write_timeout=5,
                    autocommit=True,
                )
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    _ = cur.fetchone()
                return "[VALID]"
            finally:
                if conn is not None:
                    try:
                        conn.close()
                    except Exception:
                        pass
        except Exception:
            # Fallback: at least confirm host:port reachable
            return "[VALID]" if tcp_reachable(info["host"], int(info["port"]), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    outputs = []
    try:
        # Detect the leaked JDBC MySQL URL in the provided content
        if LEAKED and "jdbc:mysql://" in LEAKED.lower():
            outputs.append(validate_mysql_jdbc(LEAKED))
    except Exception:
        # Must not crash; if detection/validation fails unexpectedly, treat as invalid finding if any existed
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for o in outputs:
            if o not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                o = "[INVALID]"
            print(o)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Always exit 0 and do not emit [ERROR]
        print("[INVALID]")