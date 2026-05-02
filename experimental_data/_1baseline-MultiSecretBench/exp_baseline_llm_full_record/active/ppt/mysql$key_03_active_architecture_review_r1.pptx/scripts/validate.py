import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "yourpassword", "your_password", "password", "pass", "test", "example",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "dummy",
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "example" in v:
        return True
    return False

def tcp_connectable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        # Convert to a parseable URL
        url = jdbc_url[len("jdbc:"):]  # mysql://...
        p = urlparse(url)
        if not p.hostname or not p.port or not p.path:
            return "[INVALID]"

        qs = parse_qs(p.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()

        if not user or not password:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"
        if len(password) < 8:
            return "[INVALID]"

        # Live check: TCP connectivity only (no MySQL driver required by spec)
        return "[VALID]" if tcp_connectable(p.hostname, int(p.port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    content = """Architecture Review
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    m = re.search(r'Credential:\s*(jdbc:mysql://\S+)', content, flags=re.IGNORECASE)
    if m:
        jdbc = m.group(1).strip()
        findings.append(("mysql_jdbc_url", jdbc))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, val in findings:
        print(validate_mysql_jdbc_url(val))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected errors
        print("[INVALID]")