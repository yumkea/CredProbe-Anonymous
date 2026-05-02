import re
import json
import base64
from urllib.parse import urlparse
import psycopg2

def is_placeholder(v):
    if v is None:
        return True
    s = str(v).strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "token", "api_key"
    }
    return s in placeholders or s == "" or "your_" in s

def validate_jwt(token):
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return False
        for p in parts[:2]:
            pad = '=' * (-len(p) % 4)
            data = base64.urlsafe_b64decode((p + pad).encode("utf-8"))
            json.loads(data.decode("utf-8"))
        return True
    except Exception:
        return False

def validate_postgres_conn(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        conn = psycopg2.connect(conn_str, connect_timeout=5, sslmode='require')
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def main():
    results = []

    postgres_uri = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
    jwt_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VybmFtZSI6IlJvZHJpZ28iLCJpZFRva2VuIjoiQUFCQkNDIiwiaWF0IjoxNTE3NTc3ODI5fQ.i2RjyH_OwaXKnvGN9Y1NNujHt2gRs4RQtVYPovmLYIo"

    # Database credential live validation
    results.append("[VALID]" if validate_postgres_conn(postgres_uri) else "[INVALID]")

    # JWT format validation
    results.append("[VALID]" if validate_jwt(jwt_token) else "[INVALID]")

    # Generic secret-like password in seeded data
    seeded_password = "123"
    if is_placeholder(seeded_password) or len(seeded_password) < 8:
        results.append("[INVALID]")
    else:
        results.append("[VALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")