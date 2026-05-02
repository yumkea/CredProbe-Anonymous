import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_str(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        port = u.port or 5432
        if not (1 <= int(port) <= 65535):
            return False
        if not u.path or u.path == "/":
            return False
        if u.username is None or u.password is None:
            return False
        user = unquote(u.username)
        pwd = unquote(u.password)
        dbname = u.path.lstrip("/")
        if not user or not pwd or not dbname:
            return False

        try:
            import psycopg2
            import psycopg2.errors
            try:
                conn = psycopg2.connect(
                    host=u.hostname,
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
                    cur.fetchone()
                    cur.close()
                finally:
                    conn.close()
                return True
            except Exception:
                return False
        except Exception:
            return tcp_check(u.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def find_postgres_urls(text):
    # Conservative: match standard URI without spaces or quotes
    pattern = re.compile(r"\bpostgres(?:ql)?://[^\s'\"<>`]+", re.IGNORECASE)
    return list(dict.fromkeys(pattern.findall(text)))

def main():
    try:
        FILE_TEXT = (
            "Mina\n"
            "Morning team, I am checking the release artifacts.\n\n"
            "Leo\n"
            "I am in the bridge and watching the logs.\n\n"
            "I just pulled the deployment notes for this environment.\n\n"
            "\n\n"
            "Mina\n\n"
            "Morning team, I am checking the release artifacts.\n\n"
            "Leo\n\n"
            "I am in the bridge and watching the logs.\n\n"
            "I just pulled the deployment notes for this environment.\n\n"
            "Please confirm this Database Connection String\n\n"
            "\n\n"
            "M Morning team, I am checking the release artifacts.\n"
            "Leo\n"
            "L I am in the bridge and watching the logs.\n"
            "I just pulled the deployment notes for this environment.\n"
            "Please confirm this Database Connection String\n\n"
            "\n\n"
            "Leo\n\n"
            "I am in the bridge and watching the logs.\n\n"
            "I just pulled the deployment notes for this environment.\n\n"
            "Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n\n"
            "\n\n"
            "L\n\n"
            "I am in the bridge and watching the logs.\n\n"
            "I just pulled the deployment notes for this environment.\n\n"
            "Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n\n"
            "\n\n"
            "I just pulled the deployment notes for this environment.\n\n"
            "Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n\n"
            "I see it. Marking this sample as active for QA labeling.\n\n"
            "\n\n"
            "Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n\n"
            "I see it. Marking this sample as active for QA labeling.\n\n"
            "Leave it for the screenshot set and then rotate it.\n"
        )

        found = []

        pg_urls = find_postgres_urls(FILE_TEXT)
        for u in pg_urls:
            found.append(("postgres_url", u))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            try:
                if kind == "postgres_url":
                    ok = validate_postgres_conn_str(value)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()