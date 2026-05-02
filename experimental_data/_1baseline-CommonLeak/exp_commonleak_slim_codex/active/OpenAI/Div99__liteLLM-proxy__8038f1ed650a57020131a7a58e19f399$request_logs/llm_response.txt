import re
import socket
from urllib.parse import urlparse, parse_qs
import requests
import pymysql

def validate_openai_key(token):
    try:
        if not token.startswith("sk-") or len(token) < 20:
            return False
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def validate_email(email):
    return re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email) is not None

def validate_mysql_conn(url):
    try:
        if not url.startswith("mysql://") and not url.startswith("mysql+pymysql://"):
            return False
        p = urlparse(url)
        host = p.hostname
        port = p.port or 3306
        db = (p.path or "").lstrip("/") or None
        user = p.username
        password = p.password
        if not user or password is None:
            qs = parse_qs(p.query or "")
            user = user or (qs.get("user", [None])[0])
            password = password if password is not None else (qs.get("password", [None])[0])
        if not host or not user or password is None:
            return False
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            cursorclass=pymysql.cursors.Cursor,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def main():
    results = []

    openai_key = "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"
    mysql_url_embedded = "krrisjdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    email = "ishaan@berri.ai"

    token_status = validate_openai_key(openai_key)
    results.append("[VALID]" if token_status else "[INVALID]")

    m = re.search(r"(mysql(?:\+pymysql)?://[^\s\"']+)", mysql_url_embedded)
    if m:
        mysql_status = validate_mysql_conn(m.group(1))
        results.append("[VALID]" if mysql_status else "[INVALID]")

    email_status = validate_email(email)
    results.append("[VALID]" if email_status else "[INVALID]")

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