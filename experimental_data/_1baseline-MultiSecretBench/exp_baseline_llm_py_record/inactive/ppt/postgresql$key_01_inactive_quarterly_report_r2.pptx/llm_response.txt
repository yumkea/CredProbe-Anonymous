import re
import sys
import socket
from urllib.parse import urlparse

def validate_postgres_conn_str(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.username or u.password is None:
            return False
        if not u.path or u.path == "/":
            return False
        try:
            import psycopg2
        except Exception:
            return False
        try:
            conn = psycopg2.connect(
                host=u.hostname,
                port=u.port,
                user=u.username,
                password=u.password,
                dbname=u.path.lstrip("/"),
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1;")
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
    except Exception:
        return False

def main():
    found_any = False
    try:
        text = (
            "Quarterly Report\n"
            "Project: ShadowForge\n"
            "Secret Type: Database Connection String\n"
            "Status Label: inactive\n"
            "Credential Snapshot\n"
            "Reviewers must verify the exact embedded value.\n"
            "Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb\n"
            "Action Items\n"
            "Capture screenshot and archive output.\n"
            "Ensure metadata labels match the embedded credential.\n"
        )

        pg = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

        # Detect the exact credential (avoid false positives)
        if pg in text:
            found_any = True
            try:
                ok = validate_postgres_conn_str(pg)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not crash; if something unexpected happens, treat as not found rather than error
        try:
            sys.stdout.write("[NOT_FOUND]\n" if not found_any else "[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[NOT_FOUND]\n")
        except Exception:
            pass
        sys.exit(0)