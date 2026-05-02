import psycopg2

def validate_postgres(conn_str):
    try:
        conn = psycopg2.connect(conn_str, connect_timeout=5)
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            print("[VALID]")
        finally:
            conn.close()
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        secret = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        validate_postgres(secret)
    except Exception:
        print("[INVALID]")