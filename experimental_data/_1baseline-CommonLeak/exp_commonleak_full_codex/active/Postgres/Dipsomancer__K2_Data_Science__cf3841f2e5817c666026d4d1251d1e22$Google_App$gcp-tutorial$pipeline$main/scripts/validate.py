import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri, timeout=5):
    try:
        import psycopg2
    except Exception:
        return False
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        conn = psycopg2.connect(uri, connect_timeout=timeout)
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        _ = cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def detect_targets(text):
    targets = []
    pg_pattern = re.compile(r"postgres(?:ql)?://[^\s'\"`]+")
    for m in pg_pattern.finditer(text):
        targets.append(("postgres", m.group(0)))
    return targets

if __name__ == "__main__":
    file_content = """from sqlalchemy import create_engine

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
    try:
        findings = detect_targets(file_content)
        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "postgres":
                    print("[VALID]" if validate_postgres_conn(value, timeout=5) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")