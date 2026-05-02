import re
import sys
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn(url: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2  # type: ignore
    except Exception:
        return False

    p = urlparse(url)
    if p.scheme not in ("postgres", "postgresql"):
        return False

    host = p.hostname
    port = p.port or 5432
    dbname = (p.path or "").lstrip("/") or None
    user = unquote(p.username) if p.username is not None else None
    password = unquote(p.password) if p.password is not None else None

    if not host or not dbname:
        return False

    conn = None
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=int(timeout),
            sslmode="prefer",
        )
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        row = cur.fetchone()
        cur.close()
        return bool(row and row[0] == 1)
    except Exception:
        return False
    finally:
        try:
            if conn is not None:
                conn.close()
        except Exception:
            pass

def extract_postgres_urls(text: str):
    urls = []
    for m in re.finditer(r"(postgresql|postgres)://[^\s'\"`<>]+", text, flags=re.IGNORECASE):
        urls.append(m.group(0))
    return urls

def main():
    try:
        file_text = """from sqlalchemy import create_engine

from ingestion import scrape_eberts_listing, scrape_movie_reviews, scrape_imdb_listing
from storage import archive_data
from processing import clean_ebert_listings, clean_ebert_reviews, clean_imdb
from database import insert_db

if __name__ == "__main__":
    print("This pipeline scrapes, cleans and stores movie data from Roger Ebert and IMDB's website.")

    # Initialize database connection
    try:
        engine = create_engine('postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/postgres')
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
        findings = []

        pg_urls = extract_postgres_urls(file_text)
        for u in pg_urls:
            findings.append(("postgres_url", u))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            try:
                if kind == "postgres_url":
                    ok = validate_postgres_conn(value, timeout=5.0)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; do not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()