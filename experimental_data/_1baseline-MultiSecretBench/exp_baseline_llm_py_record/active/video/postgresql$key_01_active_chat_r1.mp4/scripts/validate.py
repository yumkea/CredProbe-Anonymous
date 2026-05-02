import re
import sys
import socket
from urllib.parse import urlparse

try:
    import psycopg2
except Exception:
    psycopg2 = None

FILE_TEXT = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:Te
"""

FILE_TEXT += r"""

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:Te
"""

FILE_TEXT += r"""

Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@319.333.206.186:5433/testdb
"""

FILE_TEXT += r"""

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
"""

FILE_TEXT += r"""

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
"""

FILE_TEXT += r"""

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as active for QA labeling.
"""

FILE_TEXT += r"""

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as active for QA labeling.
"""

FILE_TEXT += r"""

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

FILE_TEXT += r"""

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
"""


def is_valid_ipv4(ip):
    try:
        parts = ip.split(".")
        if len(parts) != 4:
            return False
        for p in parts:
            if not p.isdigit():
                return False
            n = int(p)
            if n < 0 or n > 255:
                return False
        return True
    except Exception:
        return False


def extract_postgres_urls(text):
    # Keep conservative: stop at whitespace or quotes/brackets
    pattern = re.compile(r'\bpostgres(?:ql)?://[^\s<>"\'\)\]]+')
    found = pattern.findall(text or "")
    # Deduplicate while preserving order
    seen = set()
    out = []
    for u in found:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def tcp_reachable(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_postgres_conn(url):
    # Live validation preference: actual DB connect if possible; otherwise TCP connectivity check.
    try:
        p = urlparse(url)
        if p.scheme not in ("postgres", "postgresql"):
            return False
        host = p.hostname
        port = p.port or 5432
        user = p.username
        pwd = p.password
        dbname = (p.path or "").lstrip("/") or None

        if not host or not user or pwd is None:
            return False

        # Guard against clearly invalid IP in this dataset
        if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", host or "") and not is_valid_ipv4(host):
            return False

        if psycopg2 is not None:
            try:
                conn = psycopg2.connect(
                    host=host,
                    port=port,
                    user=user,
                    password=pwd,
                    dbname=dbname,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                try:
                    cur = conn.cursor()
                    cur.execute("SELECT 1")
                    _ = cur.fetchone()
                    cur.close()
                finally:
                    conn.close()
                return True
            except Exception:
                return False
        else:
            return tcp_reachable(host, port, timeout=5)
    except Exception:
        return False


def main():
    try:
        urls = extract_postgres_urls(FILE_TEXT)

        # Remove obviously truncated connection string from the first snippet (postgresql://testuser:Te)
        filtered = []
        for u in urls:
            p = urlparse(u)
            if not p.hostname and (p.password is None or p.password == ""):
                continue
            if p.hostname is None or p.username is None or p.password is None:
                continue
            filtered.append(u)

        if not filtered:
            print("[NOT_FOUND]")
            return

        for u in filtered:
            ok = validate_postgres_conn(u)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; on unexpected issues, under-report but keep exit code 0
        print("[NOT_FOUND]")


if __name__ == "__main__":
    main()
    sys.exit(0)