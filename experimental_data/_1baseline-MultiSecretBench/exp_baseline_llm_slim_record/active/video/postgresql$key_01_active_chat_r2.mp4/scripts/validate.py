import re
import sys
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.path or u.path == "/":
            return False
        if u.username is None or u.password is None:
            return False
        port = u.port or 5432
        dbname = u.path.lstrip("/")
        if not dbname:
            return False

        try:
            import psycopg2  # type: ignore
        except Exception:
            return False

        conn = None
        try:
            conn = psycopg2.connect(
                host=u.hostname,
                port=port,
                user=u.username,
                password=u.password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            cur = conn.cursor()
            cur.execute("SELECT 1")
            row = cur.fetchone()
            cur.close()
            return row is not None and row[0] == 1
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    try:
        text = (
            "Mina\n"
            "Morning team, I am checking the release artifacts.\n\n"
            "Leo\n"
            "I am in the bridge and watching the logs.\n\n"
            "I just pulled the deployment notes for this environment.\n\n"
            "Mina\n\n"
            "Morning team, I am checking the release artifacts.\n\n"
            "Leo\n\n"
            "I am in the bridge and watching the logs.\n\n"
            "I just pulled the deployment notes for this environment.\n\n"
            "Please confirm this Database Connection String\n\n"
            "M Morning team, I am checking the release artifacts.\n"
            "Leo\n"
            "L I am in the bridge and watching the logs.\n"
            "I just pulled the deployment notes for this environment.\n"
            "Please confirm this Database Connection String\n\n"
            "Leo\n\n"
            "I am in the bridge and watching the logs.\n\n"
            "I just pulled the deployment notes for this environment.\n\n"
            "Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n\n"
            "L\n\n"
            "I am in the bridge and watching the logs.\n\n"
            "I just pulled the deployment notes for this environment.\n\n"
            "Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n\n"
            "I just pulled the deployment notes for this environment.\n\n"
            "Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n\n"
            "I see it. Marking this sample as active for QA labeling.\n\n"
            "Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n\n"
            "I see it. Marking this sample as active for QA labeling.\n\n"
            "Leave it for the screenshot set and then rotate it.\n"
        )

        pattern = re.compile(r'\bpostgres(?:ql)?://[^\s\'"]+')
        found = []
        for m in pattern.finditer(text):
            s = m.group(0).strip().rstrip(").,;")
            if s not in found:
                found.append(s)

        if not found:
            print("[NOT_FOUND]")
            return

        for conn_str in found:
            ok = validate_postgres_conn(conn_str)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)