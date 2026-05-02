import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    # Example: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False

        url = jdbc_url[len("jdbc:"):]  # mysql://...
        p = urlparse(url)

        if p.scheme != "mysql":
            return False
        if not p.hostname or not p.port:
            return False

        qs = parse_qs(p.query, keep_blank_values=True)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        user = unquote(user)
        password = unquote(password)

        # Basic sanity checks
        if not user or not password:
            return False
        # placeholder checks
        placeholder_re = re.compile(r"^(x+|changeme|change_me|your_.*|todo|example|test(_)?(key|token|password)?|<.*?>)$", re.I)
        if placeholder_re.match(password.strip()) or placeholder_re.match(user.strip()):
            return False

        # Live validation: attempt real MySQL connect and SELECT 1
        try:
            import pymysql
        except Exception:
            # If library unavailable, fall back to connectivity check only
            return tcp_check(p.hostname, int(p.port), timeout=5)

        try:
            conn = pymysql.connect(
                host=p.hostname,
                port=int(p.port),
                user=user,
                password=password,
                database=p.path.lstrip("/") or None,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                autocommit=True,
                charset="utf8mb4",
                cursorclass=pymysql.cursors.Cursor,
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
    except Exception:
        return False

def main():
    findings = []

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

    # Extract MySQL JDBC URLs
    jdbc_mysql_re = re.compile(r"\bjdbc:mysql://[^\s\"']+")
    for m in jdbc_mysql_re.finditer(content):
        findings.append(("mysql_jdbc", m.group(0).strip()))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val)
                safe_print("[VALID]" if ok else "[INVALID]")
            else:
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected top-level error
        safe_print("[INVALID]")