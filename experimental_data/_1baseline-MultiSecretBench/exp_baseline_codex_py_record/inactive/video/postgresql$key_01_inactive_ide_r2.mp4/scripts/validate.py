import psycopg2

def validate_postgres(conn_str):
    try:
        conn = psycopg2.connect(conn_str, connect_timeout=5)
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

if __name__ == "__main__":
    try:
        secrets = [
            "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        ]
        if not secrets:
            print("[NOT_FOUND]")
        else:
            for s in secrets:
                print(validate_postgres(s))
    except Exception:
        print("[INVALID]")