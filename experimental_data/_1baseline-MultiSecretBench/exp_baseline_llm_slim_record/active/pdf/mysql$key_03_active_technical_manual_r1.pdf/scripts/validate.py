import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

import pymysql


def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]
        p = urlparse(url)

        if p.scheme != "mysql" or not p.hostname:
            return "[INVALID]"

        host = p.hostname
        port = p.port or 3306
        db = (p.path or "").lstrip("/") or None

        qs = parse_qs(p.query or "")
        user = qs.get("user", [None])[0]
        password = qs.get("password", [None])[0]
        if user is not None:
            user = unquote(user)
        if password is not None:
            password = unquote(password)

        if not user or password is None or password == "":
            return "[INVALID]"

        try:
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                database=db,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                charset="utf8mb4",
                autocommit=True,
            )
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    cur.fetchone()
                return "[VALID]"
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except pymysql.err.OperationalError:
            return "[INVALID]"
        except Exception:
            # If MySQL library errors unexpectedly, fall back to basic TCP reachability
            try:
                with socket.create_connection((host, int(port)), timeout=5):
                    return "[INVALID]"
            except Exception:
                return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main():
    try:
        content = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MySQL JDBC URL
Status Label: active
Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""

        jdbc_candidates = re.findall(r'\bjdbc:mysql://[^\s"\'<>]+', content)
        # De-duplicate while preserving order
        seen = set()
        jdbc_candidates = [x for x in jdbc_candidates if not (x in seen or seen.add(x))]

        outputs = []
        for jdbc in jdbc_candidates:
            outputs.append(validate_mysql_jdbc_url(jdbc))

        if not outputs:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(outputs) + "\n")
    except Exception:
        # Must not crash; if something unexpected happens, treat as no usable validation
        sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    main()