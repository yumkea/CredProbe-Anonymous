import re
import sys
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.path or p.path == "/":
            return False
        if p.username is None or p.password is None:
            return False
        return True
    except Exception:
        return False

def validate_postgres_live(uri):
    try:
        import psycopg2  # allowed
    except Exception:
        # Fallback: if we cannot import driver, use TCP reachability as weak live check
        try:
            p = urlparse(uri)
            if not validate_postgres_uri(uri):
                return False
            return tcp_check(p.hostname, int(p.port), timeout=5)
        except Exception:
            return False

    try:
        p = urlparse(uri)
        if not validate_postgres_uri(uri):
            return False
        dbname = p.path.lstrip("/")
        user = unquote(p.username) if p.username else ""
        password = unquote(p.password) if p.password else ""
        host = p.hostname
        port = int(p.port)
        conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                cur.fetchone()
        finally:
            try:
                conn.close()
            except Exception:
                pass
        return True
    except Exception:
        return False

def extract_candidates(text):
    # Prefer under-reporting: only clear, full URIs
    pattern = re.compile(r"\bpostgresql://[^\s'\"<>`]+", re.IGNORECASE)
    cands = pattern.findall(text)
    # Deduplicate preserving order
    seen = set()
    out = []
    for c in cands:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out

def main():
    file_text = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:Te
"""

    file_text += """
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:Te
"""

    file_text += """
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@319.333.206.186:5433/testdb
"""

    file_text += """
Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
"""

    file_text += """
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
"""

    file_text += """
I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as active for QA labeling.
"""

    file_text += """
I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as active for QA labeling.
"""

    file_text += """
Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

    file_text += """
Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

    candidates = extract_candidates(file_text)

    # Filter out obviously truncated/invalid ones early
    validated = []
    for c in candidates:
        if validate_postgres_uri(c):
            validated.append(c)

    if not validated:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for uri in validated:
        try:
            ok = validate_postgres_live(uri)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; if something unexpected happens, print INVALID (not ERROR) and exit 0
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)