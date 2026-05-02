import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

import pymysql

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "yourtokenhere", "your_token_here", "todo", "tbd", "xxx", "xxxx", "example",
        "<placeholder>", "{placeholder}", "placeholder", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "placeholder" in v:
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]
    parsed = urlparse(url)
    if parsed.scheme != "mysql":
        return False
    host = parsed.hostname
    port = parsed.port or 3306
    db = (parsed.path or "").lstrip("/")
    if not host or not db:
        return False
    qs = parse_qs(parsed.query or "")
    user = qs.get("user", [None])[0]
    password = qs.get("password", [None])[0]
    if user is None or password is None:
        return False
    user = unquote(user)
    password = unquote(password)
    if is_placeholder(user) or is_placeholder(password):
        return False

    # Live validation: attempt MySQL connection and run SELECT 1 (read-only).
    try:
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            ssl=None,
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    found = 0
    outputs = []

    text = """Internal Incident Review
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

    # Extract JDBC MySQL URL(s) from provided content
    jdbc_candidates = re.findall(r"\bjdbc:mysql://[^\s]+", text)
    for jdbc in jdbc_candidates:
        found += 1
        try:
            ok = validate_mysql_jdbc_url(jdbc)
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID per item is impossible here, so emit a single INVALID.
        # This is conservative while keeping exit code 0.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)