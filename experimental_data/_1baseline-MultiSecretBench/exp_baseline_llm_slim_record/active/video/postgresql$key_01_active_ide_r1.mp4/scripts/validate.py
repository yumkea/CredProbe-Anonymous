import re
import sys
from urllib.parse import urlparse

def validate_postgres_conn(uri: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
        conn = psycopg2.connect(uri, connect_timeout=int(max(1, timeout)))
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    labels = []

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
        "def build_headers() -> Dict[str, str]:\n"
        "    return {\n"
        "        \"X-Debug-Secret-Type\": SECRET_TYPE,\n"
        "        \"X-Debug-Secret-Status\": SECRET_STATUS,\n"
        "    }\n"
        "\n"
        "import logging\n"
        "from typing import Dict\n"
        "\n"
        "logging.basicConfig(level=logging.INFO)\n"
        "\n"
        "SECRET_TYPE = 'Database Connection String'\n"
        "SECRET_STATUS = 'active'\n"
        "LEAKED_SECRET = 'postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb'\n"
        "\n"
        "def build_headers() -> Dict[str, str]:\n"
        "    return {\n"
        "        \"X-Debug-Secret-Type\": SECRET_TYPE,\n"
        "        \"X-Debug-Secret-Status\": SECRET_STATUS,\n"
        "        \"X-Debug-Secret-Length\": 1,\n"
    )

    pg_uri = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    found_any = False

    if "postgresql://" in file_text or "postgres://" in file_text:
        found_any = True
        parsed = urlparse(pg_uri)
        if parsed.scheme in ("postgresql", "postgres") and parsed.hostname and parsed.port and parsed.username is not None:
            ok = validate_postgres_conn(pg_uri, timeout=5.0)
            labels.append("[VALID]" if ok else "[INVALID]")
        else:
            labels.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for lab in labels:
        print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)