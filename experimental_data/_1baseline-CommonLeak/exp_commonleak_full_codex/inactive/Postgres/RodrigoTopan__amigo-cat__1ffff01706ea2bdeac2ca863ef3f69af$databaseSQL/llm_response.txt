import re
import json
import base64
from urllib.parse import urlparse
import psycopg2

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "your_token_here", "placeholder", "none", "null"
    }
    return s in placeholders

def validate_jwt(token):
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return False
        def b64url_decode(seg):
            seg += "=" * (-len(seg) % 4)
            return base64.urlsafe_b64decode(seg.encode("utf-8"))
        header = json.loads(b64url_decode(parts[0]).decode("utf-8"))
        payload = json.loads(b64url_decode(parts[1]).decode("utf-8"))
        return isinstance(header, dict) and isinstance(payload, dict)
    except Exception:
        return False

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        conn = psycopg2.connect(conn_str, connect_timeout=5, sslmode="require")
        cur = conn.cursor()
        cur.execute("SELECT 1")
        row = cur.fetchone()
        cur.close()
        conn.close()
        return row is not None and row[0] == 1
    except Exception:
        return False

def main():
    labels = []

    postgres_uri = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
    if validate_postgres_conn(postgres_uri):
        labels.append("[VALID]")
    else:
        labels.append("[INVALID]")

    jwt_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VybmFtZSI6IlJvZHJpZ28iLCJpZFRva2VuIjoiQUFCQkNDIiwiaWF0IjoxNTE3NTc3ODI5fQ.i2RjyH_OwaXKnvGN9Y1NNujHt2gRs4RQtVYPovmLYIo"
    labels.append("[VALID]" if validate_jwt(jwt_token) else "[INVALID]")

    # Generic secrets by key names in content
    generic_values = [
        ("senha", "abc123"),
        ("PASSWORD", "123"),
    ]
    for _, v in generic_values:
        if is_placeholder(v) or len(v) < 8:
            labels.append("[INVALID]")
        else:
            labels.append("[VALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for l in labels:
            print(l)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")