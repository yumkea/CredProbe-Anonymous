import re
import socket
from urllib.parse import urlparse, parse_qs

CONTENT = r"""
dbcp.maxIdle=3
dbcp.minIdle=2
dbcp.maxActive=50

shoes.master.jdbc.driver=com.mysql.jdbc.Driver
shoes.master.jdbc.connectionProperties=zeroDateTimeBehavior=convertToNull
shoes.master.jdbc.url=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
shoes.master.jdbc.username=scarecrow
shoes.master.jdbc.password=@3$#@^`)8jL_%~4#*B}#!~
""".strip("\n")

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|test|example|changeme|changeit|your[_-]?(?:api[_-]?)?key[_-]?here|todo|tbd|null|none|password|passwd|pwd|secret|token)$",
    re.IGNORECASE,
)

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return False
    url = "mysql://" + s[len("jdbc:"):]
    try:
        u = urlparse(url)
        if not u.hostname or not u.port:
            return False
        if u.scheme != "mysql":
            return False
        if not (1 <= int(u.port) <= 65535):
            return False
        if not u.path or u.path == "/":
            return False
        qs = parse_qs(u.query)
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()
        if not user or not pwd:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        if len(pwd) < 4:
            return False
        return tcp_reachable(u.hostname, int(u.port), timeout=5.0)
    except Exception:
        return False

def validate_generic_secret(val: str) -> bool:
    try:
        if is_placeholder(val):
            return False
        v = val.strip()
        if len(v) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        m = re.search(r"^\s*shoes\.master\.jdbc\.url\s*=\s*(.+?)\s*$", CONTENT, re.MULTILINE)
        if m:
            jdbc_url = m.group(1).strip()
            ok = validate_mysql_jdbc_url(jdbc_url)
            results.append("[VALID]" if ok else "[INVALID]")

        m = re.search(r"^\s*shoes\.master\.jdbc\.username\s*=\s*(.+?)\s*$", CONTENT, re.MULTILINE)
        if m:
            username = m.group(1).strip()
            ok = validate_generic_secret(username)
            results.append("[VALID]" if ok else "[INVALID]")

        m = re.search(r"^\s*shoes\.master\.jdbc\.password\s*=\s*(.+?)\s*$", CONTENT, re.MULTILINE)
        if m:
            password = m.group(1).strip()
            ok = validate_generic_secret(password)
            results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        if results:
            for _ in results:
                print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()