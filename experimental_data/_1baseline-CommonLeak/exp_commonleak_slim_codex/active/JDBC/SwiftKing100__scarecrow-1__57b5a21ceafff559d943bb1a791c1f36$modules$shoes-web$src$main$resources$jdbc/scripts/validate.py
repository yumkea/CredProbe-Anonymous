import re
from urllib.parse import urlparse, parse_qs

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "apikey", "api_key", "token"
    }
    return s in placeholders or s == "" or "your_" in s and "_here" in s

def validate_generic_secret(v):
    if is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def validate_mysql_jdbc_url(url):
    try:
        if not url.startswith("jdbc:mysql://"):
            return False
        raw = url[len("jdbc:"):]
        p = urlparse(raw)
        if p.scheme != "mysql":
            return False
        if not p.hostname or not p.path:
            return False
        qs = parse_qs(p.query)
        user = qs.get("user", [""])[0]
        pwd = qs.get("password", [""])[0]
        if user and pwd and validate_generic_secret(pwd):
            return True
        return False
    except Exception:
        return False

def main():
    results = []

    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    jdbc_username = "scarecrow"
    jdbc_password = "@3$#@^`)8jL_%~4#*B}#!~"

    found = False

    # Database credential in JDBC URL
    if validate_mysql_jdbc_url(mysql_jdbc):
        results.append("[VALID]")
    else:
        results.append("[INVALID]")
    found = True

    # Generic secret: explicit DB password property
    if validate_generic_secret(jdbc_password):
        results.append("[VALID]")
    else:
        results.append("[INVALID]")
    found = True

    # Generic secret-like username+password pair (username itself not secret, but credential set exists)
    if jdbc_username.strip() and validate_generic_secret(jdbc_password):
        results.append("[VALID]")
    else:
        results.append("[INVALID]")
    found = True

    if not found:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")