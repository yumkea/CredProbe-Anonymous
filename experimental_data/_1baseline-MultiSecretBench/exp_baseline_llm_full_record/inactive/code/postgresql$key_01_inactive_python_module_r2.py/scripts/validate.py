import re
import sys
from urllib.parse import urlparse

def validate_postgres_conn_str(conn: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2  # type: ignore
        from psycopg2 import OperationalError  # type: ignore

        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.path or u.path == "/":
            return False

        dbname = u.path.lstrip("/")
        user = u.username or ""
        password = u.password or ""
        host = u.hostname
        port = u.port or 5432

        try:
            conn_obj = psycopg2.connect(
                dbname=dbname,
                user=user,
                password=password,
                host=host,
                port=port,
                connect_timeout=int(max(1, timeout)),
                sslmode="prefer",
            )
            try:
                cur = conn_obj.cursor()
                try:
                    cur.execute("SELECT 1")
                    cur.fetchone()
                finally:
                    cur.close()
            finally:
                conn_obj.close()
            return True
        except OperationalError:
            return False
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        text = (
            "import logging\n"
            "from typing import Dict\n"
            "\n"
            "logging.basicConfig(level=logging.INFO)\n"
            "\n"
            "SECRET_TYPE = 'Database Connection String'\n"
            "SECRET_STATUS = 'inactive'\n"
            "LEAKED_SECRET = 'postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb'\n"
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

        found_any = False
        outputs = []

        # Detect PostgreSQL connection strings
        conn_strings = set(re.findall(r"(postgres(?:ql)?://[^\s'\"<>]+)", text))
        for cs in sorted(conn_strings):
            found_any = True
            try:
                ok = validate_postgres_conn_str(cs, timeout=5.0)
                outputs.append("[VALID]" if ok else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; emit something that does not raise.
        print("[INVALID]")

if __name__ == "__main__":
    main()