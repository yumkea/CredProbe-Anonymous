import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "your key",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder",
        "testtest", "password", "passw0rd"
    ]
    if any(p in v for p in placeholders):
        return True
    if re.fullmatch(r"[x\*]{4,}", v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]
        u = urlparse(url)
        if u.scheme != "mysql":
            return "[INVALID]"
        host = u.hostname
        port = u.port or 3306
        db = (u.path or "").lstrip("/")
        if not host or not db:
            return "[INVALID]"

        qs = parse_qs(u.query or "", keep_blank_values=True)
        user = unquote(qs.get("user", [""])[0] or "")
        pwd = unquote(qs.get("password", [""])[0] or "")
        if not user or not pwd:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd):
            return "[INVALID]"

        # Live check: only TCP reachability for MySQL host:port (no auth attempt required by spec for JDBC URL)
        return "[VALID]" if tcp_check(host, int(port), timeout=5) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_secrets(text: str):
    found = []
    # MySQL JDBC URL
    for m in re.finditer(r"\bjdbc:mysql://[^\s]+", text):
        found.append(("mysql_jdbc", m.group(0)))
    return found

def main():
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        items = extract_secrets(content)
        if not items:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in items:
            if kind == "mysql_jdbc":
                sys.stdout.write(validate_mysql_jdbc_url(val) + "\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for safety
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()