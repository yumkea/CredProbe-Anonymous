import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtoken",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def validate_postgres_conn(uri: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
        from psycopg2 import OperationalError
    except Exception:
        return False
    try:
        conn = psycopg2.connect(uri, connect_timeout=int(max(1, timeout)))
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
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
    except Exception as e:
        return False

def b64url_decode(data: str) -> bytes:
    pad = "=" * ((4 - (len(data) % 4)) % 4)
    return base64.urlsafe_b64decode(data + pad)

def validate_jwt(token: str) -> bool:
    try:
        parts = token.strip().split(".")
        if len(parts) != 3:
            return False
        header_b = b64url_decode(parts[0])
        payload_b = b64url_decode(parts[1])
        header = json.loads(header_b.decode("utf-8", "strict"))
        payload = json.loads(payload_b.decode("utf-8", "strict"))
        if not isinstance(header, dict) or not isinstance(payload, dict):
            return False
        if "alg" not in header or "typ" not in header:
            return False
        sig = parts[2]
        if not re.fullmatch(r"[A-Za-z0-9_-]{10,}", sig or ""):
            return False
        return True
    except Exception:
        return False

def main():
    found = []

    postgres_uri = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
    found.append(("postgresql_uri", postgres_uri))

    jwt_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VybmFtZSI6IlJvZHJpZ28iLCJpZFRva2VuIjoiQUFCQkNDIiwiaWF0IjoxNTE3NTc3ODI5fQ.i2RjyH_OwaXKnvGN9Y1NNujHt2gRs4RQtVYPovmLYIo"
    found.append(("jwt", jwt_token))

    if not found:
        safe_print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "postgresql_uri":
                if validate_postgres_conn(value, timeout=5.0):
                    safe_print("[VALID]")
                else:
                    safe_print("[INVALID]")
            elif kind == "jwt":
                safe_print("[VALID]" if validate_jwt(value) else "[INVALID]")
            else:
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")