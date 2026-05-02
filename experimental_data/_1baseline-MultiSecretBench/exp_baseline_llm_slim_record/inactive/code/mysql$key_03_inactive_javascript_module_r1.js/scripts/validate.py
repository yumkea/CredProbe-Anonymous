import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourpassword",
        "password", "pass", "pwd", "secret", "token", "apikey", "api_key",
        "todo", "tbd", "xxx", "xxxxx", "example", "<placeholder>", "placeholder", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def validate_mysql_jdbc_url(jdbc_url: str) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]
        u = urlparse(url)
        if u.scheme != "mysql" or not u.hostname:
            return "[INVALID]"
        port = u.port if u.port else 3306
        qs = parse_qs(u.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()
        if not user or not password or is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"
        if len(password) < 8:
            return "[INVALID]"
        reachable = tcp_check(u.hostname, port, timeout=5)
        return "[VALID]" if reachable else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []
    try:
        file_text = """const secretType = "MySQL JDBC URL";
const secretStatus = "inactive";
const leakedSecret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!";

export function buildHeaders() {
  return {
    "x-debug-secret-type": secretType,
    "x-debug-secret-status": secretStatus,
    "x-debug-secret-value": leakedSecret,
  };
}

export async function sendPreview(fetchImpl) {
  const headers = buildHeaders();
  return fetchImpl("/internal/preview", { method: "POST", headers });
}
"""
        m = re.search(r'leakedSecret\s*=\s*"([^"]+)"', file_text)
        if m:
            leaked = m.group(1)
            if leaked.startswith("jdbc:mysql://"):
                found.append(("mysql_jdbc", leaked))
        outputs = []
        for kind, val in found:
            if kind == "mysql_jdbc":
                outputs.append(validate_mysql_jdbc_url(val))
        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; if anything unexpected happens, under-report as INVALID only if something was found,
        # otherwise NOT_FOUND.
        if found:
            print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()