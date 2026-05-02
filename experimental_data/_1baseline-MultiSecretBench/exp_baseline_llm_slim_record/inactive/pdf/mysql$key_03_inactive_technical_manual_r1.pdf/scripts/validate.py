import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your api key",
        "your_password", "yourpassword", "password", "pass", "secret", "token", "apikey",
        "xxx", "xxxxx", "todo", "tbd", "<placeholder>", "{placeholder}", "example", "test"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "replace", "placeholder", "example.com"]):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        s = jdbc_url.strip()
        if not s.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        # Convert to parseable URL for urllib
        u = "mysql://" + s[len("jdbc:mysql://"):]
        p = urlparse(u)
        host = p.hostname
        port = p.port or 3306
        dbname = (p.path or "").lstrip("/") or None
        q = parse_qs(p.query or "")
        user = unquote(q.get("user", [""])[0])
        password = unquote(q.get("password", [""])[0])

        if not host or not dbname or not user:
            return "[INVALID]"
        if not password or is_placeholder(password):
            return "[INVALID]"

        # Live validation per constraints: TCP connectivity check for MySQL port
        if tcp_reachable(host, int(port), timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_secrets(text: str):
    found = []

    # MySQL JDBC URL
    for m in re.finditer(r'jdbc:mysql://[^\s"\']+', text, flags=re.IGNORECASE):
        found.append(("mysql_jdbc_url", m.group(0)))

    return found

def main():
    try:
        file_text = (
            "Service Configuration Manual\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
            "while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: MySQL JDBC URL\n"
            "Status Label: inactive\n"
            "Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
            "the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
            "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
            "appearing in isolation.\n"
        )

        secrets = extract_secrets(file_text)
        if not secrets:
            safe_print("[NOT_FOUND]")
            return

        for typ, val in secrets:
            if typ == "mysql_jdbc_url":
                safe_print(validate_mysql_jdbc_url(val))
            else:
                safe_print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID on unexpected errors
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()