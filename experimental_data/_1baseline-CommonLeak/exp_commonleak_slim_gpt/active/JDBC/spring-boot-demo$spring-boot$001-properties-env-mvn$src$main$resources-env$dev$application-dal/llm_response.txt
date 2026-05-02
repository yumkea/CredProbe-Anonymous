import re
import socket
from urllib.parse import urlparse, parse_qs

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
    "yourtokenhere", "your_token_here", "todo", "tbd", "xxx", "example", "test",
    "<placeholder>", "placeholder", "none", "null"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'")
    if not v:
        return True
    lv = v.lower()
    if lv in PLACEHOLDERS:
        return True
    if "your_" in lv and ("key" in lv or "token" in lv or "password" in lv or "secret" in lv):
        return True
    if lv.startswith("example") or lv.endswith("example"):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    # Example: jdbc:mysql://host:port/db?user=u&password=p
    try:
        if not jdbc_url or not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]  # mysql://...
        parsed = urlparse(url)
        host = parsed.hostname
        port = parsed.port or 3306
        dbname = (parsed.path or "").lstrip("/") or None
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [None])[0] or "").strip()
        password = (qs.get("password", [None])[0] or "")
        if not host or not dbname or not user:
            return "[INVALID]"
        if is_placeholder(password) or len(password) < 8:
            return "[INVALID]"
        # Live validation required by prompt: actually connect. If libs unavailable, fall back to reachability.
        try:
            import pymysql  # allowed
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=dbname,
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
            # If auth fails or connection fails, mark invalid (cannot verify usable)
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(name: str, value: str) -> str:
    try:
        if is_placeholder(value):
            return "[INVALID]"
        v = (value or "").strip()
        if len(v) < 8:
            return "[INVALID]"
        # If looks like empty YAML value
        if v in {"|", ">", "''", '""'}:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    content = """spring:
  datasource:
    url: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
    username: root
    password:
"""

    # Extract JDBC URL
    m = re.search(r'^\s*url\s*:\s*(\S.+?)\s*$', content, re.MULTILINE)
    if m:
        jdbc_url = m.group(1).strip()
        if "jdbc:mysql://" in jdbc_url:
            findings.append(("mysql_jdbc", jdbc_url))

    # Extract explicit username/password keys (as potential secrets)
    mu = re.search(r'^\s*username\s*:\s*(.*?)\s*$', content, re.MULTILINE)
    if mu:
        username = mu.group(1).strip()
        if username != "" and not is_placeholder(username):
            findings.append(("generic_username", username))

    mp = re.search(r'^\s*password\s*:\s*(.*?)\s*$', content, re.MULTILINE)
    if mp:
        pwd = mp.group(1).strip()
        # Only treat as finding if non-empty (per spec requires non-empty value)
        if pwd != "":
            findings.append(("generic_password", pwd))

    outputs = []
    for kind, value in findings:
        try:
            if kind == "mysql_jdbc":
                outputs.append(validate_mysql_jdbc_url(value))
            elif kind in {"generic_password"}:
                outputs.append(validate_generic_secret(kind, value))
            elif kind in {"generic_username"}:
                # Username alone is not a secret; validate as non-secret -> mark INVALID to avoid noise
                outputs.append("[INVALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                line = "[INVALID]"
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID as per instructions
        print("[INVALID]")