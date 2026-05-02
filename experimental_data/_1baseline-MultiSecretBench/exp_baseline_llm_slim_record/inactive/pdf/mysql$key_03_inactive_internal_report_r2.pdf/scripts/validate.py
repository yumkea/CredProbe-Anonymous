import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

import pymysql


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_password", "your_pass", "your_key", "your_api_key",
        "your_api_key_here", "your_token", "your_secret", "todo", "tbd", "example", "sample",
        "<placeholder>", "placeholder", "xxxx", "xxx", "test", "testing"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "{", "}", "your_", "insert_", "replace_"]):
        return True
    return False


def validate_mysql_jdbc(jdbc_url: str, timeout: float = 5.0) -> str:
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        if parsed.scheme != "mysql":
            return "[INVALID]"
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/") or None
        qs = parse_qs(parsed.query or "")
        user = unquote(qs.get("user", [""])[0])
        password = unquote(qs.get("password", [""])[0])

        if not host or not user or password is None:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"

        try:
            with socket.create_connection((host, port), timeout=timeout):
                pass
        except Exception:
            return "[INVALID]"

        try:
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=db,
                connect_timeout=timeout,
                read_timeout=timeout,
                write_timeout=timeout,
                autocommit=True,
                charset="utf8mb4",
            )
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    cur.fetchone()
                return "[VALID]"
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"


def extract_candidates(text: str):
    cands = []
    pattern = re.compile(r'\bjdbc:mysql://[^\s"<>]+', re.IGNORECASE)
    for m in pattern.finditer(text):
        cands.append(m.group(0))
    return cands


def main():
    try:
        content = (
            "Internal Incident Review\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
            "while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: MySQL JDBC URL\n"
            "Status Label: inactive\n"
            "Exact Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
            "the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
            "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
            "appearing in isolation.\n"
        )

        candidates = extract_candidates(content)
        if not candidates:
            print("[NOT_FOUND]")
            return

        for jdbc in candidates:
            print(validate_mysql_jdbc(jdbc))
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass


if __name__ == "__main__":
    main()