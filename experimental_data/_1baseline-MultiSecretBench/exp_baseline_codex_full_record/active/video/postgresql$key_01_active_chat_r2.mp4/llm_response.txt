import re
import sys
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.path or p.username is None or p.password is None:
            return False
        port = p.port if p.port else 5432
        if not (1 <= int(port) <= 65535):
            return False
        if len(p.path.strip("/")) == 0:
            return False
        # Live validation via psycopg2 if available/reachable
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=p.hostname,
                port=port,
                user=p.username,
                password=p.password,
                dbname=p.path.lstrip("/"),
                connect_timeout=5
            )
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            conn.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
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
        pattern = r'postgres(?:ql)?://[^\s\'"<>]+'
        found = re.findall(pattern, text, flags=re.IGNORECASE)
        if not found:
            print("[NOT_FOUND]")
            return

        for conn in found:
            if validate_postgres_conn(conn):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()