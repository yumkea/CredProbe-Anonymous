import re
import socket
from urllib.parse import urlparse, unquote

import psycopg2


def validate_postgres_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.path:
            return False
        dbname = p.path.lstrip("/").split("/")[0] if p.path else ""
        if not dbname:
            return False
        user = unquote(p.username) if p.username else ""
        password = unquote(p.password) if p.password else ""
        port = p.port or 5432
        if not user or not password:
            return False

        conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=p.hostname,
            port=port,
            connect_timeout=int(timeout),
            sslmode="prefer",
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return bool(row and row[0] == 1)
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except psycopg2.Error:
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
        found = []

        # Postgres connection strings
        for m in re.finditer(r"(postgres(?:ql)?://[^\s'\"`]+)", text, re.IGNORECASE):
            found.append(m.group(1))

        if not found:
            print("[NOT_FOUND]")
            return

        for uri in found:
            ok = validate_postgres_uri(uri, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; treat as invalid validation attempt
        print("[INVALID]")


if __name__ == "__main__":
    main()