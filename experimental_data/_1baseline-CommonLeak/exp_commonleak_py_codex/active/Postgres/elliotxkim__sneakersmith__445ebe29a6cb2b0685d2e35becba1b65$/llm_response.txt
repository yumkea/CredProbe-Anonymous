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

def is_placeholder(v):
    p = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "null", "none"}
    return v.strip().lower() in p

def validate_generic_secret(v):
    if not v or is_placeholder(v) or len(v.strip()) < 8:
        return "[INVALID]"
    return "[VALID]"

def main():
    results = []

    sql_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    cloud_name = "paulsg10"
    api_key = "721966153875552"
    api_secret = "oaH3O93G_GGRneNJcp2c975OTiI"

    if re.match(r"^postgres(?:ql)?://", sql_url):
        results.append(validate_postgres(sql_url))

    # API_KEY and API_SECRET as generic secrets (no provider-specific pattern matched)
    if re.search(r"^[A-Za-z0-9_\-]{8,}$", api_key):
        results.append(validate_generic_secret(api_key))
    if re.search(r"^[A-Za-z0-9_\-]{8,}$", api_secret):
        results.append(validate_generic_secret(api_secret))

    # CLOUD_NAME is not treated as secret/PII target alone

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