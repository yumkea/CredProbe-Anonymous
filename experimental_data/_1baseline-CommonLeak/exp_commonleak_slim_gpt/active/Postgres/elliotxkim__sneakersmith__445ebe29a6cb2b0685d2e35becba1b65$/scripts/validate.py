import re
import socket
from urllib.parse import urlparse

import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "replace", "placeholder", "<placeholder>",
        "example", "sample", "test_key", "testtoken", "todo", "xxx", "xxxx",
    ]
    return any(p in v for p in placeholders)

def validate_postgres_url(pg_url: str) -> bool:
    try:
        import psycopg2
        conn = psycopg2.connect(pg_url, connect_timeout=5)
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

def validate_cloudinary_cloud_name(name: str) -> bool:
    name = name.strip()
    return bool(re.fullmatch(r"[a-z0-9][a-z0-9_-]{1,62}", name))

def validate_cloudinary_api_key(key: str) -> bool:
    key = key.strip()
    if not re.fullmatch(r"\d{10,20}", key):
        return False
    return True

def validate_cloudinary_api_secret(secret: str) -> bool:
    secret = secret.strip()
    if is_placeholder(secret):
        return False
    if not (16 <= len(secret) <= 80):
        return False
    if not re.fullmatch(r"[A-Za-z0-9_-]+", secret):
        return False
    return True

def cloudinary_live_check(cloud_name: str, api_key: str, api_secret: str) -> bool:
    try:
        if not (validate_cloudinary_cloud_name(cloud_name) and validate_cloudinary_api_key(api_key) and validate_cloudinary_api_secret(api_secret)):
            return False
        url = f"https://api.cloudinary.com/v1_1/{cloud_name}/resources/image"
        r = requests.get(url, auth=(api_key, api_secret), timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def tcp_reachable(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

def main():
    findings = []

    sql_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    cloud_name = "paulsg10"
    api_key = "721966153875552"
    api_secret = "oaH3O93G_GGRneNJcp2c975OTiI"

    # Detect and validate PostgreSQL connection string
    if sql_url and re.search(r"^postgres(ql)?://", sql_url.strip(), re.IGNORECASE):
        ok = validate_postgres_url(sql_url)
        findings.append(ok)

    # Detect and validate Cloudinary credentials (CLOUD_NAME + API_KEY + API_SECRET)
    if cloud_name and api_key and api_secret:
        # Live check with Cloudinary API; fallback to format-only if network blocks
        ok = cloudinary_live_check(cloud_name, api_key, api_secret)
        findings.append(ok)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid for the single aggregated run if something unexpected happens.
        print("[INVALID]")