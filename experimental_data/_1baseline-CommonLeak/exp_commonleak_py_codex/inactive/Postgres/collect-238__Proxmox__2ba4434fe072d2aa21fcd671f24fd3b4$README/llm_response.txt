import re

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "", "changeme", "change_me", "your-password", "your_password", "password",
        "pass", "pwd", "example", "test", "todo", "xxx", "admin", "root", "public"
    }
    if s in placeholders:
        return True
    if "your-" in s or "your_" in s or "<" in s or ">" in s:
        return True
    return False

def valid_email(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", v) is not None

def valid_conn_mysql(v: str) -> bool:
    return re.fullmatch(r"mysql://[^:\s/]+:[^@\s]+@(?:\d{1,3}\.){3}\d{1,3}:\d{1,5}/[^\s?]+(?:\?[^\s]+)?", v) is not None

def valid_conn_pg(v: str) -> bool:
    return re.fullmatch(r"postgresql://[^:\s/]+:[^@\s]+@(?:\d{1,3}\.){3}\d{1,3}:\d{1,5}/[^\s?]+(?:/[^\s?]+)?(?:\?[^\s]+)?", v) is not None

def main():
    findings = []

    email = "admin@example.com"
    findings.append(valid_email(email))

    mysql_url = "mysql://admin:password@192.168.100.26:3306/homeassistant?charset=utf8mb4"
    findings.append(valid_conn_mysql(mysql_url) and not is_placeholder("password"))

    pg_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/homeassistant?client_encoding=utf8"
    findings.append(valid_conn_pg(pg_url))

    generic_passwords = ["pass", "admin", "admin", "changeme", "public", "root", "openmediavault"]
    for p in generic_passwords:
        findings.append(not is_placeholder(p) and len(p) >= 8)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")