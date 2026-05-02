import re
import json
import base64
import socket
from urllib.parse import urlparse

def safe_b64url_decode(seg: str) -> bytes:
    seg = seg.strip()
    pad = '=' * ((4 - (len(seg) % 4)) % 4)
    return base64.urlsafe_b64decode(seg + pad)

def validate_postgres_uri(uri: str) -> bool:
    try:
        import psycopg2
        conn = psycopg2.connect(uri, connect_timeout=5, sslmode="require")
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

def validate_jwt(token: str) -> bool:
    try:
        parts = token.strip().split(".")
        if len(parts) != 3:
            return False
        header_b = safe_b64url_decode(parts[0])
        payload_b = safe_b64url_decode(parts[1])
        header = json.loads(header_b.decode("utf-8", "strict"))
        payload = json.loads(payload_b.decode("utf-8", "strict"))
        if not isinstance(header, dict) or not isinstance(payload, dict):
            return False
        if "alg" not in header or "typ" not in header:
            return False
        return True
    except Exception:
        return False

def main():
    labels = []

    # Extracted from file content
    pg_uri = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
    jwt_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VybmFtZSI6IlJvZHJpZ28iLCJpZFRva2VuIjoiQUFCQkNDIiwiaWF0IjoxNTE3NTc3ODI5fQ.i2RjyH_OwaXKnvGN9Y1NNujHt2gRs4RQtVYPovmLYIo"

    # Validate PostgreSQL connection string (live DB connect)
    try:
        parsed = urlparse(pg_uri)
        if parsed.scheme in ("postgresql", "postgres") and parsed.hostname and parsed.port and parsed.path:
            labels.append("[VALID]" if validate_postgres_uri(pg_uri) else "[INVALID]")
        else:
            labels.append("[INVALID]")
    except Exception:
        labels.append("[INVALID]")

    # Validate JWT format
    try:
        labels.append("[VALID]" if validate_jwt(jwt_token) else "[INVALID]")
    except Exception:
        labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        print("[INVALID]")