import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourapikeyhere",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
        "password", "pass", "secret", "token", "apikey", "api_key", "key"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "your_", "insert_", "replace_me"]):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or not port:
            return False
        s = socket.create_connection((host, int(port)), timeout=timeout)
        try:
            s.close()
        except Exception:
            pass
        return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    s = (jdbc_url or "").strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return False
    u = s[len("jdbc:"):]  # mysql://...
    p = urlparse(u)
    host = p.hostname
    port = p.port or 3306
    q = parse_qs(p.query or "")
    user = unquote(q.get("user", [""])[0] or "")
    password = unquote(q.get("password", [""])[0] or "")
    dbname = (p.path or "").lstrip("/")

    if not host or not dbname or not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False

    reachable = tcp_check(host, port, timeout=5.0)
    if not reachable:
        return False

    try:
        import pymysql  # type: ignore
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=dbname,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        finally:
            try:
                conn.close()
            except Exception:
                pass
        return True
    except Exception:
        return False

def extract_candidates(text: str):
    found = []
    # MySQL JDBC URL
    for m in re.finditer(r'jdbc:mysql://[^\s"\'<>]+', text, flags=re.IGNORECASE):
        found.append(("mysql_jdbc_url", m.group(0)))
    return found

def main():
    try:
        file_text = """const secretType = "MySQL JDBC URL";
const secretStatus = "active";
const leakedSecret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!";

export function buildHeaders() {
  return {
    "x-debug-secret-type": secretType,
    "x-debug-secret-status": secretStatus,
    "x-debug-secret-value": leakedSecret,
  };
}

export async function sendPreview(fetchImpl) {
  const headers = buildHeaders();
  return fetchImpl("/internal/preview", { method: "POST", headers });
}
"""
        candidates = extract_candidates(file_text)
        if not candidates:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in candidates:
            ok = False
            try:
                if kind == "mysql_jdbc_url":
                    ok = validate_mysql_jdbc_url(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()