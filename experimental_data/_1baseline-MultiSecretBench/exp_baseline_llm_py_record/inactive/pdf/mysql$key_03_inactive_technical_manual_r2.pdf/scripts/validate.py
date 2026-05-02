import re
import socket
import sys
from urllib.parse import urlparse, parse_qs

def safe_print(label):
    sys.stdout.write(label + "\n")

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s):
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key-here", "your_api_key_here",
        "yourpassword", "your_password", "password", "pass", "secret", "token", "apikey", "api_key",
        "xxx", "xxxxx", "todo", "tbd", "<placeholder>", "placeholder", "example", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    if "placeholder" in v or "your_" in v:
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False
        u = jdbc_url[len("jdbc:"):]
        parsed = urlparse(u)
        if parsed.scheme.lower() != "mysql":
            return False
        if not parsed.hostname or not parsed.port:
            return False
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [""])[0]
        pwd = (qs.get("password") or [""])[0]
        if not user or not pwd or is_placeholder(user) or is_placeholder(pwd):
            return False
        if len(pwd) < 8:
            return False
        return tcp_check(parsed.hostname, int(parsed.port), timeout=5)
    except Exception:
        return False

def main():
    try:
        content = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MySQL JDBC URL
Status Label: inactive
Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
        found = []

        # MySQL JDBC URL extraction (prefer exact credential line)
        m = re.search(r"Exact Credential:\s*(jdbc:mysql://[^\s]+)", content, re.IGNORECASE)
        if m:
            found.append(("mysql_jdbc", m.group(1).strip()))
        else:
            for m2 in re.finditer(r"\bjdbc:mysql://[^\s]+", content, re.IGNORECASE):
                found.append(("mysql_jdbc", m2.group(0).strip()))

        if not found:
            safe_print("[NOT_FOUND]")
            return

        for kind, val in found:
            try:
                if kind == "mysql_jdbc":
                    ok = validate_mysql_jdbc_url(val)
                    safe_print("[VALID]" if ok else "[INVALID]")
                else:
                    safe_print("[INVALID]")
            except Exception:
                safe_print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID and exit 0
        try:
            safe_print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()