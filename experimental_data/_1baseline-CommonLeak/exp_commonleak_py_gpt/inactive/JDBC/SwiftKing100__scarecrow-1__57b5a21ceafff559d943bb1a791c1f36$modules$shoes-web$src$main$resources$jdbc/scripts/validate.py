import re
import socket
from urllib.parse import urlparse, parse_qs

CONTENT = r"""
dbcp.maxIdle=3
dbcp.minIdle=2
dbcp.maxActive=50

shoes.master.jdbc.driver=com.mysql.jdbc.Driver
shoes.master.jdbc.connectionProperties=zeroDateTimeBehavior=convertToNull
shoes.master.jdbc.url=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
shoes.master.jdbc.username=scarecrow
shoes.master.jdbc.password=@3$#@^`)8jL_%~4#*B}#!~
""".strip("\n")

PLACEHOLDERS = {
    "changeme", "change_me", "yourpassword", "your_password", "yourpass", "your_pass",
    "yourkey", "your_key", "yourapikey", "your_api_key", "yourtoken", "your_token",
    "todo", "tbd", "xxx", "xxxx", "example", "test", "placeholder", "<placeholder>",
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    vl = v.lower()
    if vl in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[xX\*]{6,}", v):
        return True
    if "your_" in vl or "your" == vl[:4]:
        return True
    return False

def validate_generic_secret(val: str) -> bool:
    if not val or not val.strip():
        return False
    if is_placeholder(val):
        return False
    v = val.strip()
    if len(v) < 8:
        return False
    return True

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def parse_mysql_jdbc_url(jdbc_url: str):
    if not jdbc_url.startswith("jdbc:"):
        return None
    u = jdbc_url[len("jdbc:"):]
    if not u.startswith("mysql://"):
        return None
    parsed = urlparse(u)
    host = parsed.hostname
    port = parsed.port or 3306
    qs = parse_qs(parsed.query)
    user = qs.get("user", [None])[0]
    password = qs.get("password", [None])[0]
    dbname = parsed.path.lstrip("/") if parsed.path else None
    return {"host": host, "port": port, "user": user, "password": password, "db": dbname}

def validate_mysql_connection(host: str, port: int, user: str, password: str, db: str):
    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=db if db else None,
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
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    findings = []

    # Extract JDBC MySQL URL
    m = re.search(r"(?mi)^\s*shoes\.master\.jdbc\.url\s*=\s*(.+?)\s*$", CONTENT)
    if m:
        jdbc_url = m.group(1).strip()
        info = parse_mysql_jdbc_url(jdbc_url)
        if info and info.get("host") and info.get("port") and info.get("user") and info.get("password"):
            findings.append(("mysql_jdbc", info))

    # Extract explicit username/password fields (generic secret validation)
    m_user = re.search(r"(?mi)^\s*shoes\.master\.jdbc\.username\s*=\s*(.+?)\s*$", CONTENT)
    if m_user:
        findings.append(("generic_secret", m_user.group(1).strip()))
    m_pass = re.search(r"(?mi)^\s*shoes\.master\.jdbc\.password\s*=\s*(.+?)\s*$", CONTENT)
    if m_pass:
        findings.append(("generic_secret", m_pass.group(1).strip()))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "mysql_jdbc":
                host = val["host"]
                port = val["port"]
                user = val["user"]
                password = val["password"]
                db = val.get("db") or "mysql"
                if not tcp_reachable(host, port, timeout=5.0):
                    print("[INVALID]")
                    continue
                ok = validate_mysql_connection(host, port, user, password, db)
                print("[VALID]" if ok else "[INVALID]")
            elif kind == "generic_secret":
                ok = validate_generic_secret(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")