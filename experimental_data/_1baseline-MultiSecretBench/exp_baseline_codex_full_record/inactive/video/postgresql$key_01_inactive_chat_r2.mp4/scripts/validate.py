import re
import socket
from urllib.parse import urlparse

def validate_postgresql_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None or not p.path or p.path == "/":
            return False
        try:
            import psycopg2
            try:
                c = psycopg2.connect(
                    host=p.hostname,
                    port=p.port,
                    user=p.username,
                    password=p.password,
                    dbname=p.path.lstrip("/"),
                    connect_timeout=5,
                    sslmode="prefer"
                )
                cur = c.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                cur.close()
                c.close()
                return True
            except Exception:
                return False
        except Exception:
            try:
                s = socket.create_connection((p.hostname, p.port), timeout=5)
                s.close()
                return True
            except Exception:
                return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String
"""

        full_text = """
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String
Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String
Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
I just pulled the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.
I just passed the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.
Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

        found = re.findall(r'postgres(?:ql)?://[^\s\'"<>`]+', full_text, flags=re.IGNORECASE)
        uniq = []
        seen = set()
        for x in found:
            if x not in seen:
                seen.add(x)
                uniq.append(x)

        if not uniq:
            print("[NOT_FOUND]")
        else:
            for conn in uniq:
                print("[VALID]" if validate_postgresql_conn(conn) else "[INVALID]")
    except Exception:
        print("[INVALID]")