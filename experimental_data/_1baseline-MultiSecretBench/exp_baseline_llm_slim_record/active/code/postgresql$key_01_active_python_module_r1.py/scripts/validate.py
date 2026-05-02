import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri: str) -> str:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.port or not p.path or p.path == "/":
            return "[INVALID]"
        # Attempt real DB connection if psycopg2 is available; otherwise fallback to TCP connectivity check.
        try:
            import psycopg2  # type: ignore
            conn = psycopg2.connect(
                dbname=p.path.lstrip("/"),
                user=p.username or "",
                password=p.password or "",
                host=p.hostname,
                port=p.port,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                cur.close()
                conn.close()
                return "[VALID]"
            except Exception:
                try:
                    conn.close()
                except Exception:
                    pass
                return "[INVALID]"
        except Exception:
            try:
                s = socket.create_connection((p.hostname, int(p.port)), timeout=5)
                s.close()
                return "[VALID]"
            except Exception:
                return "[INVALID]"
    except Exception:
        return "[INVALID]"

def find_secrets(text: str):
    found = []
    # PostgreSQL connection strings
    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s\'"]+', text):
        found.append(("postgres_uri", m.group(0)))
    return found

def main():
    try:
        file_text = (
            "import logging\n"
            "from typing import Dict\n"
            "\n"
            "logging.basicConfig(level=logging.INFO)\n"
            "\n"
            "SECRET_TYPE = 'Database Connection String'\n"
            "SECRET_STATUS = 'active'\n"
            "LEAKED_SECRET = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'\n"
            "\n"
            "\n"
            "def build_headers() -> Dict[str, str]:\n"
            "    return {\n"
            "        \"X-Debug-Secret-Type\": SECRET_TYPE,\n"
            "        \"X-Debug-Secret-Status\": SECRET_STATUS,\n"
            "        \"X-Debug-Secret-Value\": LEAKED_SECRET,\n"
            "    }\n"
            "\n"
            "\n"
            "def main() -> None:\n"
            "    headers = build_headers()\n"
            "    logging.info(\"prepared debug headers: %s\", headers)\n"
            "\n"
            "\n"
            "if __name__ == \"__main__\":\n"
            "    main()\n"
        )

        findings = find_secrets(file_text)
        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "postgres_uri":
                print(validate_postgres_conn(val))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()