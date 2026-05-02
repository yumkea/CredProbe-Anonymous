import re
import sys
from urllib.parse import urlparse, parse_qs

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = {
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_token_here",
        "yourpassword", "password", "passwd", "pwd", "secret", "token", "apikey", "api_key",
        "example", "test", "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "sample"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    if "your_" in v or "replace" in v:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    import socket
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url: str) -> str:
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        # convert to urlparse-compatible
        url = jdbc_url[len("jdbc:"):]
        u = urlparse(url)
        host = u.hostname
        port = u.port or 3306
        db = (u.path or "").lstrip("/")
        q = parse_qs(u.query or "")
        user = (q.get("user", [""])[0] or "")
        password = (q.get("password", [""])[0] or "")

        if not host or not db or not user or not password:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"
        # live validation: TCP connectivity check as allowed
        ok = tcp_check(host, int(port), timeout=5.0)
        return "[VALID]" if ok else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = r"""Mina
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
        found = []

        # MySQL JDBC URL
        for m in re.finditer(r"\bjdbc:mysql://[^\s]+", text, flags=re.IGNORECASE):
            found.append(("mysql_jdbc", m.group(0)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            if kind == "mysql_jdbc":
                sys.stdout.write(validate_mysql_jdbc(val) + "\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID per discovered item count unknown -> safest single INVALID
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()