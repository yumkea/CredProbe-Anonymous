import re
import base64
import json
import socket
from urllib.parse import urlparse, parse_qs
import requests
import pymysql

def validate_openai_key(key):
    try:
        if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key or ""):
            return False
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False

def validate_mysql_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("mysql", "mysql+pymysql"):
            return False
        host = p.hostname
        port = p.port or 3306
        db = (p.path or "").lstrip("/") or None
        qs = parse_qs(p.query or "")
        user = p.username or (qs.get("user", [None])[0])
        password = p.password or (qs.get("password", [None])[0])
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
            autocommit=True,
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

def validate_email(email):
    try:
        return re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", email or "") is not None
    except Exception:
        return False

def main():
    findings = []

    openai_key = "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"
    mysql_conn = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    email = "ishaan@berri.ai"

    if openai_key:
        findings.append(validate_openai_key(openai_key))
    if mysql_conn:
        normalized = mysql_conn.replace("jdbc:", "", 1) if mysql_conn.startswith("jdbc:") else mysql_conn
        findings.append(validate_mysql_url(normalized))
    if email:
        findings.append(validate_email(email))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")