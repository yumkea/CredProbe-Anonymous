import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_url(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        port = u.port or 5432
        if not (1 <= int(port) <= 65535):
            return False
        if not u.username or u.password is None:
            return False
        if not u.path or u.path == "/":
            return False
        return True
    except Exception:
        return False

def validate_postgres_live(conn_str, timeout=5):
    # Prefer real DB auth if psycopg2 is available; otherwise fall back to TCP reachability.
    try:
        import psycopg2
        from psycopg2 import OperationalError
        u = urlparse(conn_str)
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")
        if not dbname:
            return False

        conn = None
        try:
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                dbname=dbname,
                connect_timeout=timeout,
                sslmode="prefer",
            )
            conn.autocommit = True
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        except OperationalError:
            return False
        except Exception:
            return False
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        # If psycopg2 isn't usable, do a TCP connectivity check as a weaker "live" signal.
        try:
            u = urlparse(conn_str)
            host = u.hostname
            port = u.port or 5432
            return tcp_check(host, port, timeout=timeout)
        except Exception:
            return False

def main():
    findings = []

    text = """from sqlalchemy import create_engine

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

    # Detect PostgreSQL connection strings (prefer under-reporting: only clear URI forms)
    pg_urls = re.findall(r"postgresql:\/\/[^\s'\"<>]+", text)
    for conn_str in pg_urls:
        if validate_postgres_url(conn_str):
            findings.append(("postgres_url", conn_str))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "postgres_url":
                ok = validate_postgres_live(value, timeout=5)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid result(s). If nothing printed, print INVALID once.
        try:
            print("[INVALID]")
        except Exception:
            pass