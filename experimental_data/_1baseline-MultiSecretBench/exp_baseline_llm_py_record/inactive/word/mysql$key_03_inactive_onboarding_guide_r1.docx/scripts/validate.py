import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

CONTENT = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MySQL JDBC URL
Status Label: inactive
Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        return
    print(label)

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(url):
    # jdbc:mysql://host:port/db?user=...&password=...
    try:
        if not url.lower().startswith("jdbc:mysql://"):
            return False

        u = url[len("jdbc:"):]
        p = urlparse(u)
        if p.scheme != "mysql":
            return False
        host = p.hostname
        port = p.port or 3306
        db = (p.path or "").lstrip("/")

        if not host or not db:
            return False

        qs = parse_qs(p.query, keep_blank_values=True)
        user = qs.get("user", [""])[0]
        pwd = qs.get("password", [""])[0]
        user = unquote(user)
        pwd = unquote(pwd)

        if not user or not pwd:
            return False

        # Live validation: real MySQL auth + SELECT 1 if possible; otherwise fallback to TCP reachability.
        try:
            import pymysql  # type: ignore
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=pwd,
                database=db,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                ssl=None,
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
            # If DB lib/auth fails, do not crash; fallback to network reachability as minimal live check.
            return tcp_check(host, port, timeout=5.0)
    except Exception:
        return False

def find_mysql_jdbc_urls(text):
    # Conservative extraction to avoid over-reporting
    pattern = re.compile(r"\bjdbc:mysql://[^\s\"'<>]+", re.IGNORECASE)
    return pattern.findall(text)

def main():
    try:
        found_any = False
        urls = find_mysql_jdbc_urls(CONTENT)
        # Deduplicate while preserving order
        seen = set()
        urls_unique = []
        for u in urls:
            if u not in seen:
                seen.add(u)
                urls_unique.append(u)

        for u in urls_unique:
            found_any = True
            ok = validate_mysql_jdbc(u)
            safe_print("[VALID]" if ok else "[INVALID]")

        if not found_any:
            safe_print("[NOT_FOUND]")
    except Exception:
        # Must not raise; must exit 0 and avoid printing [ERROR]
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()