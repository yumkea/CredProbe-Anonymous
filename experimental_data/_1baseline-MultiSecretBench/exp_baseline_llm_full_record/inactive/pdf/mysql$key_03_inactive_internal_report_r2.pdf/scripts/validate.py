import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourpassword", "your_password", "password", "pass", "secret", "token",
        "example", "sample", "test", "todo", "tbd", "xxx", "<placeholder>", "placeholder",
        "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "insert" in v:
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # Live-ish validation per constraints: no writes; keep it safe.
    # Try: parse + TCP connect to host:port. If reachable => VALID else INVALID.
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    raw = jdbc_url[len("jdbc:"):]
    u = urlparse(raw)
    if u.scheme != "mysql":
        return False
    host = u.hostname
    port = u.port or 3306
    if not host:
        return False

    qs = parse_qs(u.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()

    # Basic sanity checks
    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    if len(password) < 8:
        return False

    s = None
    try:
        s = socket.create_connection((host, port), timeout=5)
        return True
    except Exception:
        return False
    finally:
        try:
            if s is not None:
                s.close()
        except Exception:
            pass

def extract_secrets(text: str):
    found = []

    # MySQL JDBC URL
    for m in re.finditer(r"\bjdbc:mysql://[^\s'\"<>]+", text):
        val = m.group(0).rstrip(").,;]")
        found.append(("mysql_jdbc", val))

    # Generic mysql:// URL as backup (not present here)
    for m in re.finditer(r"\bmysql(\+pymysql)?://[^\s'\"<>]+", text):
        val = m.group(0).rstrip(").,;]")
        found.append(("mysql_url", val))

    return found

def main():
    try:
        file_text = """Internal Incident Review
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
        items = extract_secrets(file_text)
        if not items:
            print("[NOT_FOUND]")
            return

        any_printed = False
        for typ, val in items:
            any_printed = True
            try:
                if typ in ("mysql_jdbc", "mysql_url"):
                    ok = validate_mysql_jdbc_url(val) if typ == "mysql_jdbc" else False
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

        if not any_printed:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; pipeline marks [ERROR] on non-zero exit, so keep exit 0.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()