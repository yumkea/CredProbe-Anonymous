import re
import socket
from urllib.parse import urlparse, unquote

import psycopg2


def print_label(label):
    # label must be exactly one of the allowed outputs
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your-key", "yourapikey", "your_api_key",
        "your_secret", "your-password", "your_password", "password", "passw0rd",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    if low in placeholders:
        return True
    if any(p in low for p in ["<your", "your_", "your-", "insert_", "replace_me"]):
        return True
    return False


def validate_postgres_url(conn_str: str) -> str:
    try:
        u = urlparse(conn_str.strip())
        if u.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username is not None else None
        password = unquote(u.password) if u.password is not None else None
        if not host or not dbname or not user or password is None:
            return "[INVALID]"
        # Live validation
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
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                row = cur.fetchone()
                if row and row[0] == 1:
                    return "[VALID]"
                return "[INVALID]"
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"


def validate_generic_secret(name: str, value: str) -> str:
    try:
        v = (value or "").strip().strip('"').strip("'")
        if is_placeholder(v):
            return "[INVALID]"
        if len(v) < 8:
            return "[INVALID]"
        # avoid treating pure numeric short-ish IDs as strong secrets
        if re.fullmatch(r"\d{6,20}", v):
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"


def validate_cloudinary_like(api_key: str, api_secret: str) -> list:
    # Cloudinary API Key typically numeric; secret typically 27+ chars base64url-ish.
    out = []
    try:
        k = (api_key or "").strip().strip('"').strip("'")
        s = (api_secret or "").strip().strip('"').strip("'")
        if re.fullmatch(r"\d{10,20}", k) and not is_placeholder(k):
            out.append("[VALID]")
        else:
            out.append("[INVALID]")
        if re.fullmatch(r"[A-Za-z0-9_\-]{16,64}", s) and not is_placeholder(s):
            out.append("[VALID]")
        else:
            out.append("[INVALID]")
    except Exception:
        out.append("[INVALID]")
    return out


def main():
    found = []

    sql_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    cloud_name = "paulsg10"
    api_key = "721966153875552"
    api_secret = "oaH3O93G_GGRneNJcp2c975OTiI"

    # Detect and validate Postgres connection string
    if "postgresql://" in sql_url or "postgres://" in sql_url:
        found.append(("postgres_url", sql_url))

    # Detect generic secrets by key name + non-empty value
    generic_kv = [
        ("API_KEY", api_key),
        ("API_SECRET", api_secret),
    ]
    for k, v in generic_kv:
        if re.search(r"(password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)", k, re.I):
            if (v or "").strip():
                found.append((k, v))

    if not found:
        print_label("[NOT_FOUND]")
        return

    printed = 0

    # Validate Postgres first (live)
    pg_label = validate_postgres_url(sql_url)
    print_label(pg_label)
    printed += 1

    # Validate API_KEY / API_SECRET (format-based; treat as cloudinary-like pair)
    for lab in validate_cloudinary_like(api_key, api_secret):
        print_label(lab)
        printed += 1

    # If for some reason nothing printed, fall back
    if printed == 0:
        print_label("[NOT_FOUND]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; output INVALID per requirement
        print_label("[INVALID]")