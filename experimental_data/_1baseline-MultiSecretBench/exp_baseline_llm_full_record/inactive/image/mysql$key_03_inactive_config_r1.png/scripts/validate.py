import re
import sys
from urllib.parse import urlparse, parse_qs

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
    "todo", "tbd", "example", "test", "xxx", "xxxx", "<placeholder>", "placeholder",
    "password", "pass", "secret", "token", "apikey", "api_key", "key"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'")
    lv = v.lower()
    if not v:
        return True
    if lv in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", lv):
        return True
    if "your" in lv and ("key" in lv or "token" in lv or "secret" in lv or "password" in lv):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        s = (jdbc_url or "").strip()
        if not s.lower().startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = s[len("jdbc:"):]
        p = urlparse(url)
        if p.scheme != "mysql" or not p.hostname:
            return "[INVALID]"
        port = p.port
        if port is None:
            port = 3306
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"
        dbname = (p.path or "").lstrip("/")
        if not dbname:
            return "[INVALID]"
        qs = parse_qs(p.query or "", keep_blank_values=True)
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()
        if not user or not password:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"
        if len(password) < 8:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    labels = []

    leaked_secret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    if leaked_secret:
        labels.append(validate_mysql_jdbc_url(leaked_secret))

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            sys.stdout.write(lab + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")