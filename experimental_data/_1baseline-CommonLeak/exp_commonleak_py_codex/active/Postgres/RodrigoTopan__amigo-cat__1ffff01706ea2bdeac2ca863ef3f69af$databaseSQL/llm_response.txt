import re
import base64
import json
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_postgres_conn(uri: str) -> str:
    try:
        import psycopg2
        conn = psycopg2.connect(uri, connect_timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT 1")
        _ = cur.fetchone()
        cur.close()
        conn.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def validate_jwt(token: str) -> str:
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return "[INVALID]"
        for p in parts[:2]:
            pad = "=" * (-len(p) % 4)
            decoded = base64.urlsafe_b64decode((p + pad).encode("utf-8"))
            json.loads(decoded.decode("utf-8"))
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(value: str) -> str:
    if not value or is_placeholder(value) or len(value.strip()) < 8:
        return "[INVALID]"
    return "[VALID]"

def main():
    findings = []

    postgres_uri = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    findings.append(validate_postgres_conn(postgres_uri))

    jwt_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VybmFtZSI6IlJvZHJpZ28iLCJpZFRva2VuIjoiQUFCQkNDIiwiaWF0IjoxNTE3NTc3ODI5fQ.i2RjyH_OwaXKnvGN9Y1NNujHt2gRs4RQtVYPovmLYIo"
    findings.append(validate_jwt(jwt_token))

    # Generic secret-like values in code context
    findings.append(validate_generic_secret("TestPass123!"))
    findings.append(validate_generic_secret("123"))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")