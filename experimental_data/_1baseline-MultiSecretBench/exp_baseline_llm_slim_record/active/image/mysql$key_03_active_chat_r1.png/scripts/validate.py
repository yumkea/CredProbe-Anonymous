import re
import socket
from urllib.parse import urlparse, parse_qs

FILE_TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the
integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        return
    print(label)

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(val):
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = {
        "changeme", "change_me", "todo", "tbd", "xxx", "xxxx", "your_key_here", "your_api_key_here",
        "<placeholder>", "placeholder", "example", "test", "dummy", "password", "secret", "token",
    }
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]
        u = urlparse(url)
        if u.scheme != "mysql" or not u.hostname:
            return False
        host = u.hostname
        port = u.port or 3306
        db = (u.path or "").lstrip("/")
        qs = parse_qs(u.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]

        if not user or not password:
            return False
        if is_placeholder(user) or is_placeholder(password):
            return False
        if len(password) < 8:
            return False
        if not db:
            return False

        # Live validation per constraints: attempt TCP reachability (not full auth) with timeout
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        findings = []

        # Detect MySQL JDBC URL with user/password in query string
        pattern = re.compile(r"jdbc:mysql://[^\s'\"<>]+", re.IGNORECASE)
        for m in pattern.finditer(FILE_TEXT):
            candidate = m.group(0).strip().rstrip(").,;")
            if "user=" in candidate.lower() and "password=" in candidate.lower():
                findings.append(candidate)

        if not findings:
            safe_print("[NOT_FOUND]")
            return

        for jdbc in findings:
            ok = validate_mysql_jdbc_url(jdbc)
            safe_print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; treat as invalid for any unhandled issues, but if nothing was found, still NOT_FOUND.
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()