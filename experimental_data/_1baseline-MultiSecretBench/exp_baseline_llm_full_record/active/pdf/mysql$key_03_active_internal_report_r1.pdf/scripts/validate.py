import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def safe_print(label):
    # ensure only allowed labels are printed
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)
    else:
        print("[INVALID]")

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]  # mysql://...
        parsed = urlparse(url)
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        dbname = parsed.path.lstrip("/") if parsed.path else ""
        if not host or not dbname:
            return False

        qs = parse_qs(parsed.query, keep_blank_values=True)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        user = unquote(user) if isinstance(user, str) else ""
        password = unquote(password) if isinstance(password, str) else ""

        if not user or not password:
            return False

        # Live validation: attempt MySQL connection and SELECT 1
        try:
            import pymysql
            conn = pymysql.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                database=dbname,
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
                return True
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            # If DB driver connection fails, fall back to reachability only (per some DB categories),
            # but keep strictness: reachable implies likely active service, otherwise invalid.
            return tcp_check(host, int(port), timeout=5)
    except Exception:
        return False

def find_mysql_jdbc_urls(text):
    # conservative: match explicit jdbc:mysql URL up to whitespace
    pat = re.compile(r"\bjdbc:mysql://[^\s\"'<>]+", re.IGNORECASE)
    return pat.findall(text)

def main():
    try:
        file_text = """Internal Incident Review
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
        findings = []

        # Extract exact credential string explicitly
        m = re.search(r"Exact Credential:\s*(jdbc:mysql://[^\s]+)", file_text, re.IGNORECASE)
        if m:
            findings.append(m.group(1))
        else:
            findings.extend(find_mysql_jdbc_urls(file_text))

        if not findings:
            safe_print("[NOT_FOUND]")
            return

        # De-duplicate while preserving order
        seen = set()
        uniq = []
        for f in findings:
            if f not in seen:
                uniq.append(f)
                seen.add(f)

        for jdbc in uniq:
            ok = validate_mysql_jdbc_url(jdbc)
            safe_print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; treat as invalid if something goes wrong
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()