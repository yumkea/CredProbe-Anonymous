import re
import socket
from urllib.parse import urlparse

def validate_mysql_jdbc_url(url: str) -> bool:
    try:
        if not url.startswith("jdbc:mysql://"):
            return False
        core = url[len("jdbc:"):]
        parsed = urlparse(core)
        if parsed.scheme != "mysql" or not parsed.hostname or not parsed.port:
            return False
        if not parsed.path or parsed.path == "/":
            return False
        if "user=" not in (parsed.query or "") or "password=" not in (parsed.query or ""):
            return False
        return True
    except Exception:
        return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    findings = []

    jdbc_url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"
    username = "root"
    password = ""

    # Database credential/connection string detection
    if validate_mysql_jdbc_url(jdbc_url):
        try:
            host_port = re.search(r"^jdbc:mysql://([^:/?#]+):(\d+)", jdbc_url)
            if host_port:
                host = host_port.group(1)
                port = int(host_port.group(2))
                findings.append("[VALID]" if tcp_check(host, port, 5.0) else "[INVALID]")
            else:
                findings.append("[INVALID]")
        except Exception:
            findings.append("[INVALID]")
    else:
        findings.append("[INVALID]")

    # Generic secret detection for query password
    query_pwd = "TestPass123!"
    placeholders = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test"}
    if query_pwd and query_pwd.strip().lower() not in placeholders and len(query_pwd) >= 8:
        findings.append("[VALID]")
    else:
        findings.append("[INVALID]")

    # Generic secret detection for explicit DB username/password params
    # username=root is non-placeholder and non-empty -> VALID
    if username and username.strip().lower() not in placeholders and len(username) >= 1:
        findings.append("[VALID]")
    else:
        findings.append("[INVALID]")

    # empty password provided as credential -> INVALID
    if password and password.strip():
        findings.append("[VALID]")
    else:
        findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            print(f)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")