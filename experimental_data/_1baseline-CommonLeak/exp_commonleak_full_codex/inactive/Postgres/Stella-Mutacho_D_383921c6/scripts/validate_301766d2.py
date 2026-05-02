import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        import psycopg2
    except Exception:
        return False
    try:
        conn = psycopg2.connect(conn_str, connect_timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def main():
    findings = []

    postgres_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
    findings.append(("postgres", postgres_url))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        try:
            if ftype == "postgres":
                ok = validate_postgres_conn(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")