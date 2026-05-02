import re
import socket
from urllib.parse import urlparse, parse_qs

try:
    import pymysql
except Exception:
    pymysql = None

CONTENT = r"""
Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MySQL JDBC URL matches the runbook exactly:
jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
""".strip("\n")


PLACEHOLDER_RE = re.compile(
    r"^(?:x{2,}|changeme|change_me|your[_-]?(?:api[_-]?key|key|token|password|secret)|todo|tbd|null|none|example|sample|test|dummy|placeholder|<.*?>)$",
    re.IGNORECASE,
)


def is_placeholder(s: str) -> bool:
    s2 = s.strip()
    return bool(PLACEHOLDER_RE.match(s2))


def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mysql_jdbc(url: str) -> bool:
    m = re.match(r"^\s*jdbc:(mysql://.+)\s*$", url, flags=re.IGNORECASE)
    if not m:
        return False
    inner = m.group(1)
    parsed = urlparse(inner)
    if parsed.scheme.lower() != "mysql":
        return False
    host = parsed.hostname
    port = parsed.port or 3306
    db = (parsed.path or "").lstrip("/")
    qs = parse_qs(parsed.query or "")
    user = (qs.get("user", [""]) or [""])[0]
    password = (qs.get("password", [""]) or [""])[0]
    if not host or not db or not user or password == "":
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False

    if pymysql is None:
        return tcp_reachable(host, port, timeout=5.0)

    try:
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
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
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False


def find_mysql_jdbc_urls(text: str):
    urls = []
    pattern = re.compile(r"jdbc:mysql://[^\s\"'<>]+", re.IGNORECASE)
    for m in pattern.finditer(text):
        u = m.group(0).strip()
        if u not in urls:
            urls.append(u)
    return urls


def main():
    results = []
    try:
        jdbc_urls = find_mysql_jdbc_urls(CONTENT)
        for u in jdbc_urls:
            ok = validate_mysql_jdbc(u)
            results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")