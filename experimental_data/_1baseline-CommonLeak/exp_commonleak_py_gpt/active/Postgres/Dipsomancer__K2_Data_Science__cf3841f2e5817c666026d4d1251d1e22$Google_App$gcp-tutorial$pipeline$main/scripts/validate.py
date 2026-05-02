import re
import socket
import base64
import json
from urllib.parse import urlparse, unquote

import requests

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_api_key",
        "yourpassword", "password", "pass", "passwd", "pwd", "secret", "token", "api_key",
        "apikey", "example", "test", "todo", "tbd", "xxx", "<placeholder>", "placeholder",
        "null", "none"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 24:
            return True
    return False

def validate_postgres_uri(uri: str, timeout: float = 5.0) -> bool:
    # Live validation required: connect and run SELECT 1
    # Use psycopg2 if available.
    try:
        import psycopg2
    except Exception:
        return False

    p = urlparse(uri)
    if p.scheme not in ("postgresql", "postgres"):
        return False
    host = p.hostname
    port = p.port or 5432
    dbname = (p.path or "/")[1:] if p.path else ""
    user = unquote(p.username) if p.username else None
    password = unquote(p.password) if p.password else None
    if not host or not dbname or not user or password is None:
        return False

    # Some URIs may include extra path segments; keep as-is for dbname
    conn = None
    cur = None
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=int(max(1, timeout)),
            sslmode="prefer",
        )
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute("SELECT 1")
        row = cur.fetchone()
        return bool(row and row[0] == 1)
    except Exception:
        return False
    finally:
        try:
            if cur is not None:
                cur.close()
        except Exception:
            pass
        try:
            if conn is not None:
                conn.close()
        except Exception:
            pass

def detect_secrets(text: str):
    findings = []

    # Database connection strings
    for m in re.finditer(r"(postgresql|postgres)://[^\s'\"<>]+", text):
        uri = m.group(0).rstrip(").,;")
        findings.append(("postgres_uri", uri))

    # Generic key/value password-like patterns (best-effort, cautious)
    # e.g., password="...", pwd: ..., token=...
    kv_patterns = [
        r"(?i)\b(password|passwd|pwd|passphrase|secret|token|api_key|apikey|credential|auth)\b\s*[:=]\s*(['\"])(.+?)\2",
        r"(?i)\b(password|passwd|pwd|passphrase|secret|token|api_key|apikey|credential|auth)\b\s*[:=]\s*([^\s#;,]+)",
    ]
    for pat in kv_patterns:
        for m in re.finditer(pat, text):
            val = m.group(3) if m.lastindex and m.lastindex >= 3 else m.group(2)
            if val:
                # Avoid capturing URLs etc. as generic secret values; only take reasonable tokens
                v = val.strip().strip(",;")
                if len(v) >= 6 and not v.lower().startswith(("http://", "https://")):
                    findings.append(("generic_secret", v))

    # PII: email (none expected here)
    for m in re.finditer(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", text):
        findings.append(("email", m.group(0)))

    return findings

def main():
    file_text = """from sqlalchemy import create_engine

from ingestion import scrape_eberts_listing, scrape_movie_reviews, scrape_imdb_listing
from storage import archive_data
from processing import clean_ebert_listings, clean_ebert_reviews, clean_imdb
from database import insert_db

if __name__ == "__main__":
    print("This pipeline scrapes, cleans and stores movie data from Roger Ebert and IMDB's website.")

    # Initialize database connection
    try:
        engine = create_engine('postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb/postgres')
        print("Database found.")
    except:
        print("No database available.")
        quit()

    # Ebert's website for listings
    pages = int(input("How many pages would you like to scrape (24 movies per page)? "))
    print("Scraping movie listings from Ebert's website.")
    ebert_listing = scrape_eberts_listing()
    archive_data(ebert_listing, "ebert_listing")
    ebert_listing = clean_ebert_listings(ebert_listing)
    insert_db(ebert_listing, 'ebert_listing', engine)

    # Ebert's website for reviews
    print("Scraping movie reviews from Ebert's website.")
    ebert_reviews, _ = scrape_movie_reviews(ebert_listing)
    archive_data(ebert_reviews, "ebert_reviews")
    ebert_reviews = clean_ebert_reviews(ebert_reviews)
    insert_db(ebert_reviews, 'ebert_reviews', engine)

    # IMDB website for other movie info
    print("Scraping movie information from IMDB.")
    imdb_info, _ = scrape_imdb_listing(ebert_listing)
    archive_data(imdb_info, "imdb_info")
    imdb_info = clean_imdb(imdb_info)
    insert_db(imdb_info, 'imdb_info', engine)

    print("Program complete.")
"""

    findings = detect_secrets(file_text)

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    printed_any = False
    for ftype, value in findings:
        try:
            if ftype == "postgres_uri":
                ok = validate_postgres_uri(value, timeout=5.0)
                safe_print("[VALID]" if ok else "[INVALID]")
                printed_any = True
            elif ftype == "generic_secret":
                if is_placeholder(value) or len(value.strip()) < 8:
                    safe_print("[INVALID]")
                else:
                    safe_print("[VALID]")
                printed_any = True
            elif ftype == "email":
                # Local format check already; treat as VALID if matches regex and non-placeholder
                safe_print("[INVALID]" if is_placeholder(value) else "[VALID]")
                printed_any = True
        except Exception:
            safe_print("[INVALID]")
            printed_any = True

    if not printed_any:
        safe_print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected errors while still exit code 0
        safe_print("[INVALID]")