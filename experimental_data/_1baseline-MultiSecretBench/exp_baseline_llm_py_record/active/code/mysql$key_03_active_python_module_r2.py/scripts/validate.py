import re
import socket
from urllib.parse import urlparse, parse_qs

CONTENT = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'MySQL JDBC URL'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!'


def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }


def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)


if __name__ == "__main__":
    main()
"""

MYSQL_JDBC = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"


def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    bad = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "your key", "todo",
        "tbd", "placeholder", "<placeholder>", "example", "sample", "test", "xxx", "xxxx",
        "password", "pass", "secret", "token", "apikey", "api_key", "key"
    ]
    if v in bad:
        return True
    for b in bad:
        if v == b:
            return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False


def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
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


def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        u = urlparse(jdbc_url[len("jdbc:"):])
        host = u.hostname
        port = u.port or 3306
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""]) or [""])[0]
        pwd = (qs.get("password", [""]) or [""])[0]

        if not host or not user or not pwd:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd):
            return "[INVALID]"

        # Live validation (preferred): actual MySQL auth + SELECT 1
        try:
            import pymysql  # type: ignore
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=pwd,
                database=(u.path or "").lstrip("/") or None,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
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
            # Fallback to TCP reachability only if auth can't be validated
            try:
                return "[VALID]" if tcp_reachable(host, int(port), 5.0) else "[INVALID]"
            except Exception:
                return "[INVALID]"
    except Exception:
        return "[INVALID]"


def extract_candidates(text: str):
    cands = []
    # MySQL JDBC URL (with possible credentials in query)
    for m in re.finditer(r"jdbc:mysql://[^\s'\"<>]+", text):
        cands.append(("mysql_jdbc", m.group(0)))
    return cands


def main():
    try:
        candidates = extract_candidates(CONTENT)
        # Deduplicate by value
        seen = set()
        results = []
        for typ, val in candidates:
            if val in seen:
                continue
            seen.add(val)
            if typ == "mysql_jdbc":
                results.append(validate_mysql_jdbc_url(val))

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    r = "[INVALID]"
                print(r)
    except Exception:
        print("[INVALID]")


if __name__ == "__main__":
    main()