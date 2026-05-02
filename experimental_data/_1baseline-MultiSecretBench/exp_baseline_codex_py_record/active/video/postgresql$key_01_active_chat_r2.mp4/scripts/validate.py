import re
import socket
from urllib.parse import urlparse
import psycopg2

def validate_postgres_conn(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        if not parsed.hostname or not parsed.username or parsed.password is None:
            return False
        port = parsed.port if parsed.port else 5432
        dbname = parsed.path.lstrip("/") if parsed.path else ""
        if not dbname:
            return False
        try:
            with socket.create_connection((parsed.hostname, port), timeout=5):
                pass
        except Exception:
            return False
        conn = psycopg2.connect(
            host=parsed.hostname,
            port=port,
            user=parsed.username,
            password=parsed.password,
            dbname=dbname,
            connect_timeout=5
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            conn.close()
            return True
        except Exception:
            try:
                conn.close()
            except Exception:
                pass
            return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        text = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String

M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Database Connection String

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as active for QA labeling.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it."""
        conn_strings = list(set(re.findall(r'postgres(?:ql)?://[^\s\'"<>]+', text)))
        if not conn_strings:
            print("[NOT_FOUND]")
        else:
            for cs in conn_strings:
                print("[VALID]" if validate_postgres_conn(cs) else "[INVALID]")
    except Exception:
        print("[INVALID]")