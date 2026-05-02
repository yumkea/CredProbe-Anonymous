import re

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "changeme", "password", "pass", "admin", "root", "public",
        "your-password", "your_api_key_here", "xxx", "todo", "example",
        "<password>", "<usr>", "enter"
    }
    return s in placeholders or s == ""

def valid_email(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", v) is not None

def valid_mysql_url(v: str) -> bool:
    return re.fullmatch(r"mysql://[^:\s]+:[^@\s]+@(?:\d{1,3}(?:\.\d{1,3}){3}|[A-Za-z0-9.-]+):\d{1,5}/[A-Za-z0-9_\-]+(?:\?[^\s]+)?", v) is not None

def valid_pg_url(v: str) -> bool:
    return re.fullmatch(r"postgresql://[^:\s]+:[^@\s]+@(?:\d{1,3}(?:\.\d{1,3}){3}|[A-Za-z0-9.-]+):\d{1,5}/[A-Za-z0-9_\-/]+(?:\?[^\s]+)?", v) is not None

def main():
    findings = []

    # Extracted values from provided content
    findings.append(("email", "admin@yacht.local", valid_email("admin@yacht.local")))
    findings.append(("email", "admin@example.com", valid_email("admin@example.com")))
    findings.append(("mysql_url", "mysql://admin:password@192.168.100.26:3306/homeassistant?charset=utf8mb4", valid_mysql_url("mysql://admin:password@192.168.100.26:3306/homeassistant?charset=utf8mb4") and not is_placeholder("password")))
    findings.append(("pg_url", "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/homeassistant?client_encoding=utf8", valid_pg_url("postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/homeassistant?client_encoding=utf8")))
    findings.append(("generic_secret", "KEYCLOAK_ADMIN_PASSWORD=changeme", not is_placeholder("changeme")))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, _, ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")