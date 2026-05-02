import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_api_key",
    "yourtoken", "your_token", "todo", "tbd", "example", "test", "testing", "sample",
    "<placeholder>", "placeholder", "xxx", "xxxx", "null", "none"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").strip()
    if not v:
        return True
    low = v.lower()
    if low in PLACEHOLDERS:
        return True
    if "your_" in low or "your-" in low:
        return True
    if low.startswith("<") and low.endswith(">"):
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(url: str) -> str:
    try:
        if not isinstance(url, str) or not url:
            return "[INVALID]"
        if "jdbc:mysql://" not in url:
            return "[INVALID]"
        u = url.strip()
        if is_placeholder(u):
            return "[INVALID]"
        # Parse as URL after stripping "jdbc:"
        raw = u[len("jdbc:"):] if u.startswith("jdbc:") else u
        parsed = urlparse(raw)
        if parsed.scheme != "mysql":
            return "[INVALID]"
        host = parsed.hostname
        port = parsed.port if parsed.port is not None else 3306
        dbname = parsed.path.lstrip("/") if parsed.path else ""
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        if not host or not dbname or not user or not password:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"
        if len(password) < 8:
            return "[INVALID]"
        # Live validation: TCP connectivity to MySQL port (no DB writes)
        if tcp_check(host, int(port), timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MySQL JDBC URL matches the runbook exactly:
jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    # Extract MySQL JDBC URLs
    for m in re.finditer(r"\bjdbc:mysql://[^\s'\"<>]+", content):
        found.append(("mysql_jdbc", m.group(0)))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
        if kind == "mysql_jdbc":
            sys.stdout.write(validate_mysql_jdbc_url(val) + "\n")
        else:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)