import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = {
        "changeme", "change_me", "your_password_here", "your_pass_here", "your_key_here",
        "your_secret_here", "your_token_here", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "example", "test", "password", "pass", "secret", "token", "apikey", "api_key", "key"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    if "placeholder" in v or "your_" in v:
        return True
    return False

def validate_mysql_jdbc(jdbc_url: str) -> bool:
    # Live validation: TCP connectivity to host:port as per requirements
    # jdbc:mysql://host:port/db?user=...&password=...
    if not jdbc_url.lower().startswith("jdbc:mysql://"):
        return False
    url = jdbc_url[len("jdbc:"):]
    u = urlparse(url)
    host = u.hostname
    port = u.port or 3306
    if not host:
        return False
    try:
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

def validate_generic_secret_value(val: str) -> bool:
    if val is None:
        return False
    v = val.strip()
    if v == "":
        return False
    if is_placeholder(v):
        return False
    return len(v) >= 8

def main():
    outputs = []

    # Embedded extracted values from file content
    mysql_jdbc = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    yaml_username = "root"
    yaml_password = ""  # empty in file

    # Extract query user/password from JDBC URL
    try:
        parsed = urlparse(mysql_jdbc[len("jdbc:"):])
        q = parse_qs(parsed.query)
        q_user = (q.get("user", [""])[0] or "").strip()
        q_pass = (q.get("password", [""])[0] or "").strip()

        # Validate JDBC URL via TCP reachability
        outputs.append("[VALID]" if validate_mysql_jdbc(mysql_jdbc) else "[INVALID]")

        # Validate credentials presence/quality (format/placeholder checks)
        if q_user:
            outputs.append("[VALID]" if validate_generic_secret_value(q_user) else "[INVALID]")
        if q_pass:
            outputs.append("[VALID]" if validate_generic_secret_value(q_pass) else "[INVALID]")

        # Validate YAML datasource.username if non-empty
        if yaml_username.strip():
            outputs.append("[VALID]" if validate_generic_secret_value(yaml_username) else "[INVALID]")

        # Validate YAML datasource.password if present (it is empty -> treat as not a found secret)
        if yaml_password.strip():
            outputs.append("[VALID]" if validate_generic_secret_value(yaml_password) else "[INVALID]")

    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    main()