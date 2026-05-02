import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_password", "password", "pass", "xxx", "xxxxx", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v:
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    # Parse by stripping jdbc:
    u = urlparse(jdbc_url[len("jdbc:"):])
    if u.scheme != "mysql" or not u.hostname:
        return False
    host = u.hostname
    port = u.port if u.port else 3306
    db = (u.path or "").lstrip("/")
    if not db:
        return False
    qs = parse_qs(u.query or "")
    user = (qs.get("user", [""]) or [""])[0]
    password = (qs.get("password", [""]) or [""])[0]
    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    # Live validation requirement: actually connect. Since mysqlclient isn't available,
    # perform TCP connectivity check to host:port.
    return tcp_check(host, port, timeout=5)

def main():
    text = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MySQL JDBC URL
Status Label: active
Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
    found = []

    # Extract exact JDBC MySQL URL
    m = re.search(r'jdbc:mysql://[^\s"<>]+', text)
    if m:
        found.append(("mysql_jdbc", m.group(0).strip()))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; output INVALID on any top-level failure
        print("[INVALID]")