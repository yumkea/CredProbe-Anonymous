import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

LEAKED_SECRET = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "todo", "tbd", "xxx", "xxxx", "example", "test", "<placeholder>", "placeholder",
    "dummy", "sample", "replace_me"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]
        p = urlparse(url)
        if p.scheme != "mysql" or not p.hostname:
            return "[INVALID]"
        port = p.port or 3306
        qs = parse_qs(p.query or "")
        user = unquote((qs.get("user", [""])[0] or "").strip())
        pwd = unquote((qs.get("password", [""])[0] or "").strip())
        if not user or not pwd:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd):
            return "[INVALID]"
        if len(pwd) < 8:
            return "[INVALID]"
        if tcp_reachable(p.hostname, int(port), timeout=5.0):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def detect_secrets(text: str):
    secrets = []
    if isinstance(text, str) and "jdbc:mysql://" in text:
        m = re.search(r"jdbc:mysql://[^\s'\"<>]+", text)
        if m:
            secrets.append(("mysql_jdbc", m.group(0)))
    return secrets

def main():
    try:
        content = (
            "import logging\n"
            "from typing import Dict\n\n"
            "logging.basicConfig(level=logging.INFO)\n\n"
            "SECRET_TYPE = 'MySQL JDBC URL'\n"
            "SECRET_STATUS = 'active'\n"
            "LEAKED_SECRET = 'jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!'\n\n"
            "def build_headers() -> Dict[str, str]:\n"
            "    return {\n"
            "        \"X-Debug-Secret-Type\": SECRET_TYPE,\n"
            "        \"X-Debug-Secret-Status\": SECRET_STATUS,\n"
            "        \"X-Debug-Secret-Value\": LEAKED_SECRET,\n"
            "    }\n\n"
            "def main() -> None:\n"
            "    headers = build_headers()\n"
            "    logging.info(\"prepared debug headers: %s\", headers)\n\n"
            "if __name__ == \"__main__\":\n"
            "    main()\n"
        )

        found = detect_secrets(content)
        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "mysql_jdbc":
                print(validate_mysql_jdbc_url(val))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()