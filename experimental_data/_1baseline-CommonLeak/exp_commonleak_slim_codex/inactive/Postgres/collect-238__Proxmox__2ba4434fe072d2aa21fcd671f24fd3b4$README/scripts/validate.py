import re

def is_placeholder(v: str) -> bool:
    p = v.strip().lower()
    placeholders = {
        "", "changeme", "password", "pass", "admin", "root", "public",
        "your-password", "your password", "your_key_here", "xxx", "todo",
        "<password>", "<usr>", "example"
    }
    if p in placeholders:
        return True
    if "your-" in p or "your_" in p or "placeholder" in p:
        return True
    return False

def validate_email(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", v) is not None

def validate_postgres_url(v: str) -> bool:
    m = re.fullmatch(r"postgres(?:ql)?://([^:@/\s]+):([^@/\s]+)@([A-Za-z0-9\.\-]+):(\d{1,5})/([^\s]+)", v)
    return m is not None

def main():
    findings = []

    email = "admin@example.com"
    findings.append(validate_email(email))

    mysql_url = "mysql://admin:password@192.168.100.26:3306/homeassistant?charset=utf8mb4"
    findings.append(not is_placeholder("password") and len("password") >= 8 and mysql_url.startswith("mysql://"))

    pg_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/homeassistant?client_encoding=utf8"
    findings.append(validate_postgres_url(pg_url))

    generic_values = [
        "pass",
        "admin",
        "admin",
        "changeme",
        "public",
        "root",
        "root",
        "openmediavault",
        "changeme"
    ]
    for v in generic_values:
        findings.append((not is_placeholder(v)) and len(v) >= 8)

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