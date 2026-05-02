import re
import json
import base64
from urllib.parse import urlparse
import psycopg2

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "placeholder", "none", "null"
    }
    return s in placeholders

def validate_jwt(token: str) -> bool:
    parts = token.split(".")
    if len(parts) != 3:
        return False
    try:
        for p in parts[:2]:
            pad = '=' * (-len(p) % 4)
            raw = base64.urlsafe_b64decode((p + pad).encode())
            json.loads(raw.decode("utf-8"))
        return True
    except Exception:
        return False

def validate_postgres_conn(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        conn = psycopg2.connect(uri, connect_timeout=5)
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

    postgres_uri = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    jwt_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VybmFtZSI6IlJvZHJpZ28iLCJpZFRva2VuIjoiQUFCQkNDIiwiaWF0IjoxNTE3NTc3ODI5fQ.i2RjyH_OwaXKnvGN9Y1NNujHt2gRs4RQtVYPovmLYIo"
    pwd1 = "123"
    pwd2 = "TestPass123!"

    found_any = False

    # Database credential (PostgreSQL URI) - live validation
    found_any = True
    results.append("[VALID]" if validate_postgres_conn(postgres_uri) else "[INVALID]")

    # JWT format validation
    found_any = True
    results.append("[VALID]" if validate_jwt(jwt_token) else "[INVALID]")

    # Generic secret-like values (passwords) from assignments / URI
    for v in (pwd1, pwd2):
        found_any = True
        if is_placeholder(v) or len(v.strip()) < 8:
            results.append("[INVALID]")
        else:
            results.append("[VALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")