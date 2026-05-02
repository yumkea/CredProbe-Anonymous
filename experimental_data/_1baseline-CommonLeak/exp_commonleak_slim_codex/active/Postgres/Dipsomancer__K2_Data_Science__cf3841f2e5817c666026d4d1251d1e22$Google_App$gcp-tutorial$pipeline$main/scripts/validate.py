import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn_str(conn):
    try:
        p = urlparse(conn)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        port = p.port or 5432
        if not (1 <= int(port) <= 65535):
            return False
        if not p.path or p.path == "/":
            return False
        # Live check per requirement: connect and execute SELECT 1 (best effort via socket reachability fallback not allowed)
        # psycopg2 is available; use it with timeout and read-only query.
        import psycopg2
        conn_obj = None
        try:
            conn_obj = psycopg2.connect(
                dbname=p.path.lstrip("/").split("/")[0],
                user=p.username,
                password=p.password,
                host=p.hostname,
                port=port,
                connect_timeout=5,
            )
            cur = conn_obj.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            conn_obj.close()
            return True
        except Exception:
            try:
                if conn_obj:
                    conn_obj.close()
            except Exception:
                pass
            return False
    except Exception:
        return False

def main():
    try:
        text = """from sqlalchemy import create_engine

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
        findings = []

        postgres_matches = re.findall(r"(postgres(?:ql)?://[^\s'\"`]+)", text, flags=re.IGNORECASE)
        for m in postgres_matches:
            findings.append(("postgres", m))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "postgres":
                ok = validate_postgres_conn_str(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()