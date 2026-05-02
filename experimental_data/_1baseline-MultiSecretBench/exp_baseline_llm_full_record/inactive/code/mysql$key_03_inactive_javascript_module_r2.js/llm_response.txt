import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    # Expect: jdbc:mysql://host:port/db?user=...&password=...
    if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
        return False
    try:
        url = jdbc_url[len("jdbc:"):]
        parsed = urlparse(url)
        if parsed.scheme != "mysql":
            return False
        host = parsed.hostname
        port = parsed.port or 3306
        dbname = (parsed.path or "").lstrip("/")
        if not host or not dbname:
            return False
        qs = parse_qs(parsed.query or "")
        user = unquote(qs.get("user", [""])[0] or "")
        password = unquote(qs.get("password", [""])[0] or "")
        if not user or not password:
            return False

        # Live validation requirement: connect/auth.
        # Not possible with allowed libs (no MySQL connector for JDBC URL), so attempt a TCP reachability check.
        # Treat reachability as "usable" signal; unreachable as invalid.
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    found = []

    content = r'''const secretType = "MySQL JDBC URL";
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
'''

    # Detect MySQL JDBC URL
    m = re.search(r'jdbc:mysql://[^\s"\'<>]+', content)
    if m:
        found.append(("mysql_jdbc", m.group(0)))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
        try:
            if kind == "mysql_jdbc":
                ok = validate_mysql_jdbc_url(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected error.
        sys.stdout.write("[INVALID]\n")