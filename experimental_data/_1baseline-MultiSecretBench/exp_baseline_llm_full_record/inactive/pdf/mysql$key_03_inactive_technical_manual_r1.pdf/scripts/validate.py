import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = {
        "changeme", "change_me", "yourpassword", "your_password", "yourpass",
        "your_key_here", "yourapikey", "your_api_key", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "<placeholder>", "placeholder",
        "test", "password", "pass", "secret", "token", "key"
    }
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v or "placeholder" in v:
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str, timeout: float = 5.0) -> bool:
    # Live validation per constraints: TCP reachability for host:port (no auth attempt mandated for JDBC)
    # Accepts jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc_url, str):
        return False
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    raw = jdbc_url[len("jdbc:"):]
    try:
        u = urlparse(raw)
    except Exception:
        return False
    if u.scheme != "mysql":
        return False
    host = u.hostname
    port = u.port or 3306
    if not host:
        return False

    qs = parse_qs(u.query, keep_blank_values=True)
    user = qs.get("user", [""])[0]
    password = qs.get("password", [""])[0]
    user = unquote(user) if user is not None else ""
    password = unquote(password) if password is not None else ""

    # Basic sanity checks to avoid false positives
    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False
    if len(password) < 4:
        return False

    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    outputs = []
    try:
        content = (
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

        # Extract JDBC MySQL URL(s)
        jdbc_matches = re.findall(r"jdbc:mysql://[^\s\"']+", content)
        seen = set()
        for m in jdbc_matches:
            if m in seen:
                continue
            seen.add(m)
            try:
                ok = validate_mysql_jdbc_url(m, timeout=5.0)
                outputs.append("[VALID]" if ok else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; on unexpected processing error, treat as no valid validation and avoid non-zero exit
        # If there was at least one detected item but we failed globally, print one INVALID.
        if outputs:
            for line in outputs:
                print(line)
        else:
            print("[INVALID]")

if __name__ == "__main__":
    main()