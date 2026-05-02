import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "yourpassword", "your_password", "yourtoken", "your_token",
        "todo", "tbd", "fixme", "example", "sample", "test", "testing",
        "<placeholder>", "{placeholder}", "xxxx", "xxx"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # Expected: jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url.startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]
    parsed = urlparse(url)
    if parsed.scheme != "mysql":
        return False
    host = parsed.hostname
    port = parsed.port or 3306
    dbname = (parsed.path or "").lstrip("/")
    if not host or not dbname:
        return False
    qs = parse_qs(parsed.query or "", keep_blank_values=True)
    user = unquote(qs.get("user", [""])[0])
    password = unquote(qs.get("password", [""])[0])

    # Strictly require presence of credentials since this is a credential snapshot
    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False

    # Live validation: actual MySQL connect + SELECT 1
    try:
        import pymysql  # allowed
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=dbname,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            charset="utf8mb4",
            autocommit=True,
        )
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
        # If MySQL library connect fails, still avoid crashing. Consider INVALID.
        return False

def extract_mysql_jdbc_credentials(text: str):
    # Capture JDBC URLs; keep conservative
    pattern = re.compile(r"\bjdbc:mysql://[^\s\"']+", re.IGNORECASE)
    return pattern.findall(text)

def main():
    file_text = (
        "Architecture Review\n"
        "Project: ShadowForge\n"
        "Secret Type: MySQL JDBC URL\n"
        "Status Label: active\n"
        "Credential Snapshot\n"
        "Reviewers must verify the exact embedded value.\n"
        "Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!\n"
        "Action Items\n"
        "Capture screenshot and archive output.\n"
        "Ensure metadata labels match the embedded credential.\n"
    )

    found_any = False
    jdbc_urls = extract_mysql_jdbc_credentials(file_text)

    for jdbc in jdbc_urls:
        found_any = True
        try:
            ok = validate_mysql_jdbc_url(jdbc)
            safe_print("[VALID]" if ok else "[INVALID]")
        except Exception:
            safe_print("[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID rather than raising.
        safe_print("[INVALID]")