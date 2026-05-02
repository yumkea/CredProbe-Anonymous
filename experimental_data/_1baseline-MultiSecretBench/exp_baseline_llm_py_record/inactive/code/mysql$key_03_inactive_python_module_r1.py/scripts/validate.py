import re
import socket
from urllib.parse import urlparse, parse_qs

LEAKED_SECRET = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "replace_me", "todo",
    "<placeholder>", "placeholder", "example", "test", "xxx", "xxxx", "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x*]+", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    s = (jdbc_url or "").strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return False

    url = s[len("jdbc:"):]
    u = urlparse(url)

    if u.scheme.lower() != "mysql":
        return False

    host = u.hostname
    port = u.port or 3306
    dbname = (u.path or "").lstrip("/")

    if not host or not dbname:
        return False

    qs = parse_qs(u.query or "")
    user = (qs.get("user", [""])[0] or "").strip()
    password = (qs.get("password", [""])[0] or "").strip()

    if not user or not password:
        return False
    if is_placeholder(user) or is_placeholder(password):
        return False

    # Live validation for DB creds is not feasible without mysql-connector; use TCP reachability as allowed.
    return tcp_check(host, int(port), timeout=5.0)

def extract_findings(text: str):
    findings = []
    if "jdbc:mysql://" in text.lower():
        # Strictly extract the provided literal JDBC URL
        m = re.search(r"(jdbc:mysql://[^\s'\"\\]+)", text, flags=re.IGNORECASE)
        if m:
            findings.append(("mysql_jdbc", m.group(1)))
    return findings

def main():
    try:
        content = (
            "import logging\n"
            "from typing import Dict\n"
            "\n"
            "logging.basicConfig(level=logging.INFO)\n"
            "\n"
            "SECRET_TYPE = 'MySQL JDBC URL'\n"
            "SECRET_STATUS = 'inactive'\n"
            "LEAKED_SECRET = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!'\n"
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

        findings = extract_findings(content)
        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            try:
                if kind == "mysql_jdbc":
                    ok = validate_mysql_jdbc_url(value)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()