import re
import base64
import json
import socket
from urllib.parse import urlparse
import psycopg2

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "null", "none", ""
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_generic_secret(v: str) -> bool:
    if not v or is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def validate_postgres_conn(uri: str) -> bool:
    try:
        conn = psycopg2.connect(uri, connect_timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def validate_mongodb_seed(seed: str) -> bool:
    try:
        host, port = seed.split(":")
        port = int(port)
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    results = []

    application_secret = "dCGrDCy3BVAUPyBfI067XRLdVYxk42MeXY2TToo8vEbe0GV2SQvSzKGWOOo4JHdL"
    if validate_generic_secret(application_secret):
        results.append("[VALID]")
    else:
        results.append("[INVALID]")

    pg_uri = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
    if validate_postgres_conn(pg_uri):
        results.append("[VALID]")
    else:
        results.append("[INVALID]")

    mongo_seed = "127.0.0.1:27017"
    if validate_mongodb_seed(mongo_seed):
        results.append("[VALID]")
    else:
        results.append("[INVALID]")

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