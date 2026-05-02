import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = {
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "password"
    }
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        host = parsed.hostname
        port = parsed.port or 3306
        db = (parsed.path or "").lstrip("/")
        qs = parse_qs(parsed.query or "")
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        user = unquote(user or "")
        password = unquote(password or "")

        if not host or not db or not user or password == "":
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"
        if len(password) < 8:
            return "[INVALID]"

        return "[VALID]" if tcp_connect(host, int(port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def detect_mysql_jdbc_urls(text: str):
    pattern = re.compile(r'jdbc:mysql://[^\s\'"]+', re.IGNORECASE)
    return pattern.findall(text)

def main():
    try:
        file_content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MySQL JDBC URL matches the runbook exactly:
jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        found_any = False

        urls = detect_mysql_jdbc_urls(file_content)
        for u in urls:
            found_any = True
            safe_print(validate_mysql_jdbc_url(u))

        if not found_any:
            safe_print("[NOT_FOUND]")
    except Exception:
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()