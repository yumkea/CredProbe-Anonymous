import re, sys, base64, json, socket
from urllib.parse import urlparse

def safe_b64url_decode(s):
    s = s.strip()
    s += "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s.encode("ascii"))

def validate_postgres_url(url):
    try:
        import psycopg2
        u = urlparse(url)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = u.username
        password = u.password
        if not all([host, port, dbname, user, password]):
            return False
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=5,
            sslmode="require",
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
        return False

def validate_jwt(jwt):
    try:
        parts = jwt.strip().split(".")
        if len(parts) != 3:
            return False
        header = json.loads(safe_b64url_decode(parts[0]).decode("utf-8", "strict"))
        payload = json.loads(safe_b64url_decode(parts[1]).decode("utf-8", "strict"))
        if not isinstance(header, dict) or not isinstance(payload, dict):
            return False
        if "alg" not in header or "typ" not in header:
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    postgres_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    jwt_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VybmFtZSI6IlJvZHJpZ28iLCJpZFRva2VuIjoiQUFCQkNDIiwiaWF0IjoxNTE3NTc3ODI5fQ.i2RjyH_OwaXKnvGN9Y1NNujHt2gRs4RQtVYPovmLYIo"

    findings.append(("postgres", postgres_url))
    findings.append(("jwt", jwt_token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "postgres":
                ok = validate_postgres_url(value)
                print("[VALID]" if ok else "[INVALID]")
            elif kind == "jwt":
                ok = validate_jwt(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")