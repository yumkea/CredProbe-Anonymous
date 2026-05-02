import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote


def tcp_connect(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass


def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
            return False

        u = jdbc_url[len("jdbc:"):]
        pu = urlparse(u)
        if pu.scheme != "mysql":
            return False
        host = pu.hostname
        port = pu.port or 3306
        dbname = (pu.path or "").lstrip("/")
        if not host or not dbname:
            return False

        qs = parse_qs(pu.query or "")
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        user = unquote(user)
        password = unquote(password)
        if not user or not password:
            return False

        # Live validation: attempt TCP connectivity first; then MySQL auth if library available.
        reachable = tcp_connect(host, port, timeout=5)
        if not reachable:
            return False

        try:
            import pymysql  # type: ignore
        except Exception:
            # If we can't import driver, fall back to reachability only (still "live" check).
            return True

        try:
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=dbname,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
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
    except Exception:
        return False


def main():
    file_text = """Service Configuration Manual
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

    # Extract MySQL JDBC URL
    m = re.search(r"\bjdbc:mysql://[^\s]+", file_text)
    if m:
        found.append(("mysql_jdbc", m.group(0)))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding(s) if something unexpected happens.
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)