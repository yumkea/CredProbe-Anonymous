import re
import socket
from urllib.parse import urlparse

def tcp_reachable(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_string(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False, None

        host = u.hostname
        port = u.port or 5432
        user = u.username
        password = u.password
        dbname = (u.path or "").lstrip("/")

        if not host or not user or password is None or not dbname:
            return False, None

        # Live validation: attempt actual DB connection if psycopg2 available; otherwise fall back to TCP reachability.
        try:
            import psycopg2  # type: ignore
            try:
                conn_obj = psycopg2.connect(
                    host=host,
                    port=port,
                    user=user,
                    password=password,
                    dbname=dbname,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                try:
                    cur = conn_obj.cursor()
                    cur.execute("SELECT 1")
                    _ = cur.fetchone()
                    cur.close()
                    conn_obj.close()
                    return True, "db"
                except Exception:
                    try:
                        conn_obj.close()
                    except Exception:
                        pass
                    return False, "db"
            except Exception:
                return False, "db"
        except Exception:
            # psycopg2 not present; use TCP as weaker live check
            return tcp_reachable(host, port, timeout=5), "tcp"
    except Exception:
        return False, None

def extract_postgres_urls(text):
    # Conservative extraction: stop at whitespace or quotes/backticks/brackets
    pat = re.compile(r'\bpostgres(?:ql)?://[^\s<>"`)\]]+')
    return pat.findall(text)

def main():
    try:
        FILE_TEXT = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String
"""

        FILE_TEXT += """

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String
"""

        FILE_TEXT += """

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
"""

        FILE_TEXT += """

L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
"""

        FILE_TEXT += """

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.
"""

        FILE_TEXT += """

I just passed the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.
"""

        FILE_TEXT += """

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

        FILE_TEXT += """

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

        urls = extract_postgres_urls(FILE_TEXT)
        # Deduplicate while preserving order
        seen = set()
        findings = []
        for u in urls:
            if u not in seen:
                seen.add(u)
                findings.append(("postgresql_url", u))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, conn in findings:
            try:
                ok, _mode = validate_postgres_conn_string(conn)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not raise; and must not print [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()