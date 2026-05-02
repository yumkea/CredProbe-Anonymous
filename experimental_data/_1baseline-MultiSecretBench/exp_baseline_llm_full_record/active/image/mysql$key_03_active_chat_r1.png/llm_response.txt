import re, sys, socket
from urllib.parse import urlparse, parse_qs, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

PLACEHOLDERS = {
    "changeme","change_me","password","pass","pwd","secret","token","key",
    "your_key_here","yourapikey","your_api_key","your_api_key_here","todo",
    "example","test","sample","placeholder","<placeholder>","xxx","xxxx","null","none"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    if low in PLACEHOLDERS:
        return True
    for p in PLACEHOLDERS:
        if p in low and len(low) <= 24:
            return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        u = jdbc_url[len("jdbc:"):]
        parsed = urlparse(u)
        host = parsed.hostname
        port = parsed.port if parsed.port is not None else 3306
        qs = parse_qs(parsed.query or "")
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        user = unquote(user)
        password = unquote(password)
        if not host or not user or not password:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"
        if len(password) < 8:
            return "[INVALID]"
        if not tcp_reachable(host, port, timeout=5.0):
            return "[INVALID]"
        try:
            import pymysql
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                database=parsed.path.lstrip("/") or None,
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
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_mysql_jdbc_urls(text: str):
    pat = re.compile(r"\bjdbc:mysql://[^\s)>\]]+", re.IGNORECASE)
    return pat.findall(text)

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the
integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    found_any = False
    outputs = []

    urls = extract_mysql_jdbc_urls(text)
    for url in urls:
        found_any = True
        outputs.append(validate_mysql_jdbc_url(url))

    if not found_any:
        safe_print("[NOT_FOUND]")
        return

    for out in outputs:
        safe_print(out)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")