import socket
import re
from urllib.parse import urlparse, parse_qs

def tcp_connect(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False
        u = urlparse(jdbc_url[len("jdbc:"):])
        if not u.hostname or not u.port:
            return False
        if not tcp_connect(u.hostname, int(u.port), timeout=5):
            return False
        # If it includes user/password params, treat as a credential-bearing secret; otherwise only connectivity.
        qs = parse_qs(u.query or "")
        if "user" in qs or "password" in qs:
            user = (qs.get("user", [""])[0] or "").strip()
            pwd = (qs.get("password", [""])[0] or "").strip()
            if not user or not pwd:
                return False
            # Placeholder check
            if re.search(r"(?i)\b(changeme|change_me|your_|todo|tbd|xxx|example|test_password|password123|passw0rd)\b", pwd):
                return False
        return True
    except Exception:
        return False

def main():
    try:
        found = []

        # Extracted secrets from provided text (deduplicated)
        mysql_jdbc_urls = [
            "jdbc:mysql://219.223.206.186:3307/testdb?user=test&password=TestPass123!",
            "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!",
        ]

        for u in mysql_jdbc_urls:
            found.append(("mysql_jdbc", u))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in found:
            ok = validate_mysql_jdbc_url(val)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; treat as invalid validation outcome
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()