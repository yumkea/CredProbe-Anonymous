import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri: str) -> str:
    try:
        import psycopg2
    except Exception:
        return "[INVALID]"
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        conn = psycopg2.connect(uri, connect_timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def validate_generic_secret(value: str) -> str:
    try:
        v = (value or "").strip()
        if not v:
            return "[INVALID]"
        placeholders = {
            "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
            "todo", "<placeholder>", "example", "test", "password", "secret"
        }
        if v.lower() in placeholders:
            return "[INVALID]"
        return "[VALID]" if len(v) >= 8 else "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    results = []
    try:
        content = """from sqlalchemy import create_engine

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
        pg_uris = re.findall(r"(postgres(?:ql)?://[^\s'\"()]+)", content, flags=re.IGNORECASE)
        for uri in pg_uris:
            results.append(validate_postgres_conn(uri))

        # Also validate extracted password as generic secret (from URI)
        for uri in pg_uris:
            try:
                parsed = urlparse(uri)
                if parsed.password is not None:
                    results.append(validate_generic_secret(parsed.password))
            except Exception:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]") else "[INVALID]")
    except Exception:
        print("[INVALID]")