import re
import socket
import sys
from urllib.parse import urlparse, parse_qs, unquote


CONTENT = r"""Environment Access Onboarding Guide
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


def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_key_here", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxx", "example", "test", "password", "<placeholder>", "placeholder",
        "not_set", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x*#\-_.]{3,}", v):
        return True
    if "your_" in v or "replace" in v:
        return True
    return False


def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # Parse a JDBC MySQL URL and try live MySQL auth via PyMySQL
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        u = urlparse(jdbc_url[len("jdbc:"):])  # strip "jdbc:"
        host = u.hostname
        port = u.port or 3306
        db = (u.path or "").lstrip("/") or None
        qs = parse_qs(u.query or "")
        user = unquote(qs.get("user", [""])[0])
        password = unquote(qs.get("password", [""])[0])

        if not host or not user or not password or is_placeholder(user) or is_placeholder(password):
            return False

        if not tcp_reachable(host, port, timeout=5.0):
            return False

        try:
            import pymysql  # allowed
        except Exception:
            return False

        conn = None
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
                charset="utf8mb4",
                autocommit=True,
            )
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        except Exception:
            return False
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False


def main():
    results = []
    try:
        # Detect explicit credential line first to avoid over-detection
        m = re.search(r"Exact Credential:\s*(jdbc:mysql://[^\s]+)", CONTENT)
        if m:
            jdbc = m.group(1).strip()
            ok = validate_mysql_jdbc_url(jdbc)
            results.append("[VALID]" if ok else "[INVALID]")
        else:
            # Fallback: any jdbc:mysql URL
            for m2 in re.finditer(r"\bjdbc:mysql://[^\s'\"<>]+", CONTENT):
                jdbc = m2.group(0).strip()
                ok = validate_mysql_jdbc_url(jdbc)
                results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(results) + "\n")
    except Exception:
        # Must not crash; on internal error, treat as invalid if something was detected else not found
        try:
            if results:
                sys.stdout.write("\n".join(["[INVALID]" for _ in results]) + "\n")
            else:
                sys.stdout.write("[NOT_FOUND]\n")
        except Exception:
            sys.stdout.write("[NOT_FOUND]\n")


if __name__ == "__main__":
    main()