import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5):
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_mysql_jdbc_url(jdbc_url):
    try:
        if not isinstance(jdbc_url, str) or not jdbc_url.startswith("jdbc:mysql://"):
            return False
        u = urlparse(jdbc_url[len("jdbc:"):])
        if u.scheme != "mysql":
            return False
        host = u.hostname
        port = u.port or 3306
        db = (u.path or "").lstrip("/")
        if not host or not db:
            return False

        qs = parse_qs(u.query or "")
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        user = unquote(user) if user else user
        password = unquote(password) if password else password
        if not user or not password:
            return False

        if not (1 <= port <= 65535):
            return False

        # Live validation (network reachability) as allowed: TCP connectivity check
        # This does not authenticate (no mysql client lib allowed), but confirms endpoint reachability.
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    try:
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
        found_any = False
        outputs = []

        # Extract JDBC MySQL URL string literals
        jdbc_pattern = re.compile(r'jdbc:mysql://[^\s"\'\\]+', re.IGNORECASE)
        for m in jdbc_pattern.finditer(content):
            found_any = True
            jdbc_url = m.group(0)
            ok = validate_mysql_jdbc_url(jdbc_url)
            outputs.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; treat as invalid if something went wrong
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    try:
        sys.exit(0)
    except Exception:
        pass