import re
import json
import base64
import socket
from urllib.parse import urlparse, unquote

import psycopg2
import requests


def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v or v in ("x", "xx", "xxx", "xxxx", "test", "example", "changeme", "change_me", "todo", "tbd", "placeholder"):
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False


def validate_postgres_conn(conn_str: str, timeout: int = 5) -> str:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgres", "postgresql"):
            return "[INVALID]"
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or "postgres"
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        if not host or not user:
            return "[INVALID]"
        connect_timeout = max(1, int(timeout))
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=connect_timeout,
            sslmode="require",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            _ = cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"


def b64url_decode(seg: str) -> bytes:
    seg = seg.strip()
    seg += "=" * ((4 - (len(seg) % 4)) % 4)
    return base64.urlsafe_b64decode(seg.encode("utf-8"))


def validate_jwt(jwt_token: str) -> str:
    try:
        if not jwt_token or jwt_token.count(".") != 2:
            return "[INVALID]"
        h, p, s = jwt_token.split(".")
        hb = b64url_decode(h)
        pb = b64url_decode(p)
        hs = json.loads(hb.decode("utf-8"))
        ps = json.loads(pb.decode("utf-8"))
        if not isinstance(hs, dict) or not isinstance(ps, dict):
            return "[INVALID]"
        if "alg" not in hs or "typ" not in hs:
            return "[INVALID]"
        if not s or not re.fullmatch(r"[A-Za-z0-9_-]+", s):
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"


def main():
    findings = []

    # Extracted from file content
    postgres_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
    jwt_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VybmFtZSI6IlJvZHJpZ28iLCJpZFRva2VuIjoiQUFCQkNDIiwiaWF0IjoxNTE3NTc3ODI5fQ.i2RjyH_OwaXKnvGN9Y1NNujHt2gRs4RQtVYPovmLYIo"

    if postgres_url:
        findings.append(("postgres", postgres_url))
    if jwt_token:
        findings.append(("jwt", jwt_token))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "postgres":
                safe_print(validate_postgres_conn(val, timeout=5))
            elif kind == "jwt":
                safe_print(validate_jwt(val))
            else:
                # Generic fallback
                if is_placeholder(val) or len(val.strip()) < 8:
                    safe_print("[INVALID]")
                else:
                    safe_print("[VALID]")
        except Exception:
            safe_print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid for safety
        safe_print("[INVALID]")