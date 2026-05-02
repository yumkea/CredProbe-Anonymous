import re
import sys
from urllib.parse import urlparse, parse_qs

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'")
    if v == "":
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your-token", "your_token", "todo", "tbd", "xxx", "example", "test",
        "<placeholder>", "placeholder", "null", "none"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    return False

def validate_mysql_jdbc(jdbc_url: str) -> bool:
    # Live validation: TCP connectivity only (pymysql requires credentials; file contains multiple conflicting creds)
    # Parse host/port from jdbc:mysql://host:port/db?... query contains user/password
    # Consider "usable" if host:port is reachable (service likely up).
    try:
        import socket
        m = re.match(r"^\s*jdbc:mysql://([^/]+)/([^?]+)(\?.*)?\s*$", jdbc_url)
        if not m:
            return False
        hostport = m.group(1)
        if ":" in hostport:
            host, port_s = hostport.rsplit(":", 1)
            port = int(port_s)
        else:
            host = hostport
            port = 3306
        host = host.strip("[]").strip()
        if not host or port <= 0 or port > 65535:
            return False
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

def main():
    labels = []

    file_text = """spring:
  datasource:
    url: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
    username: root
    password:
"""

    # Detect JDBC MySQL URL
    jdbc_urls = re.findall(r"(jdbc:mysql://[^\s\"']+)", file_text)
    for jdbc in jdbc_urls:
        ok = validate_mysql_jdbc(jdbc)
        labels.append("[VALID]" if ok else "[INVALID]")

        # Extract query credentials and validate generic secret-ness
        try:
            if jdbc.startswith("jdbc:mysql://"):
                rest = jdbc[len("jdbc:"):]
                u = urlparse(rest)
                qs = parse_qs(u.query)
                for key in ("user", "username"):
                    if key in qs and qs[key]:
                        user_val = qs[key][0]
                        if is_placeholder(user_val) or len(user_val.strip()) < 1:
                            labels.append("[INVALID]")
                        else:
                            labels.append("[VALID]")
                        break
                if "password" in qs and qs["password"]:
                    pw_val = qs["password"][0]
                    if is_placeholder(pw_val) or len(pw_val.strip()) < 8:
                        labels.append("[INVALID]")
                    else:
                        labels.append("[VALID]")
        except Exception:
            labels.append("[INVALID]")

    # Detect standalone datasource username/password entries (generic secrets)
    # username: root (not a secret) -> do not output
    # password: (empty) -> invalid secret if considered
    try:
        m_pw = re.search(r"(?mi)^\s*password\s*:\s*(.*)\s*$", file_text)
        if m_pw:
            pw = m_pw.group(1).strip()
            if pw == "" or is_placeholder(pw) or len(pw) < 8:
                labels.append("[INVALID]")
            else:
                labels.append("[VALID]")
    except Exception:
        labels.append("[INVALID]")

    if not labels:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(labels) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID on unexpected errors
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass