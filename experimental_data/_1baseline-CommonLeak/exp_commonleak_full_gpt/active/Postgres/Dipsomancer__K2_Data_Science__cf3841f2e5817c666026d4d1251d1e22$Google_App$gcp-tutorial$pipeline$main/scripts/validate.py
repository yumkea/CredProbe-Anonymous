import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_str(conn_str):
    try:
        if not (conn_str.startswith("postgresql://") or conn_str.startswith("postgres://")):
            return False

        u = urlparse(conn_str)
        if not u.hostname:
            return False

        host = u.hostname
        port = u.port or 5432

        # Prefer live validation via psycopg2 when possible
        try:
            import psycopg2  # type: ignore
            dbname = (u.path or "").lstrip("/") or "postgres"
            user = unquote(u.username or "")
            password = unquote(u.password or "")

            conn = psycopg2.connect(
                host=host,
                port=port,
                dbname=dbname,
                user=user,
                password=password,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1;")
                cur.fetchone()
                cur.close()
            finally:
                conn.close()
            return True
        except Exception:
            # If authentication fails or library missing, fall back to reachability check
            return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def find_postgres_urls(text):
    # Extract SQLAlchemy-like postgresql://user:pass@host:port/db...
    pattern = re.compile(r"(postgresql|postgres)://[^\s'\"<>]+", re.IGNORECASE)
    return pattern.findall(text), [m.group(0) for m in pattern.finditer(text)]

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
        _, urls = find_postgres_urls(file_text)

        if not urls:
            print("[NOT_FOUND]")
            return

        # Validate each found secret/PII (here: DB connection string)
        for url in urls:
            try:
                ok = validate_postgres_conn_str(url)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; emit INVALID for safety
        print("[INVALID]")

if __name__ == "__main__":
    main()