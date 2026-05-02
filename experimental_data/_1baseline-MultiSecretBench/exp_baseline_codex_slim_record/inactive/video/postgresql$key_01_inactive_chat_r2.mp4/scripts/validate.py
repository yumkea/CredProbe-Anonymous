import re
import sys
from urllib.parse import urlparse
import psycopg2

def validate_postgres(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.path or p.username is None or p.password is None:
            return "[INVALID]"
        dbname = p.path.lstrip("/")
        if not dbname:
            return "[INVALID]"
        conn = psycopg2.connect(
            host=p.hostname,
            port=p.port or 5432,
            user=p.username,
            password=p.password,
            dbname=dbname,
            connect_timeout=5,
            sslmode="prefer"
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = """Mina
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
Leave it for the screenshot set and then rotate it."""
        pattern = r'postgres(?:ql)?://[^\s\'"<>`]+'
        found = re.findall(pattern, content, flags=re.IGNORECASE)
        unique = []
        seen = set()
        for s in found:
            if s not in seen:
                seen.add(s)
                unique.append(s)

        if not unique:
            print("[NOT_FOUND]")
            return

        for conn_str in unique:
            print(validate_postgres(conn_str))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()