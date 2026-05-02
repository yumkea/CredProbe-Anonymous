import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
            return False

        u = jdbc_url[len("jdbc:"):]
        parsed = urlparse(u)

        if parsed.scheme != "mysql":
            return False
        if not parsed.hostname:
            return False

        port = parsed.port if parsed.port is not None else 3306

        qs = parse_qs(parsed.query or "")
        user = (qs.get("user", [""])[0] or "").strip()
        password = (qs.get("password", [""])[0] or "").strip()

        if not user or not password:
            return False

        # Live validation per constraints: for MySQL, do TCP reachability check
        return tcp_check(parsed.hostname, port, timeout=5.0)
    except Exception:
        return False

def main():
    try:
        findings = []

        text = r'''const secretType = "MySQL JDBC URL";
const secretStatus = "active";
const leakedSecret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!";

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

        m = re.search(r'jdbc:mysql://[^\s"\'`]+', text)
        if m:
            jdbc = m.group(0)
            ok = validate_mysql_jdbc_url(jdbc)
            findings.append("[VALID]" if ok else "[INVALID]")

        if not findings:
            print("[NOT_FOUND]")
        else:
            for line in findings:
                print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()