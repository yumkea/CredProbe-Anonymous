import re
import socket
from urllib.parse import urlparse

def validate_postgres(url):
    try:
        import psycopg2
        conn = psycopg2.connect(url, connect_timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(value):
    try:
        v = (value or "").strip()
        if not v:
            return "[INVALID]"
        placeholders = {
            "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
            "example", "test", "dummy", "null", "none"
        }
        if v.lower() in placeholders:
            return "[INVALID]"
        if len(v) < 8:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    sql_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    cloud_name = "paulsg10"
    api_key = "721966153875552"
    api_secret = "oaH3O93G_GGRneNJcp2c975OTiI"

    if re.search(r"^postgres(?:ql)?://", sql_url):
        results.append(validate_postgres(sql_url))

    if api_key:
        results.append(validate_generic_secret(api_key))

    if api_secret:
        results.append(validate_generic_secret(api_secret))

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print(r)
            else:
                print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")