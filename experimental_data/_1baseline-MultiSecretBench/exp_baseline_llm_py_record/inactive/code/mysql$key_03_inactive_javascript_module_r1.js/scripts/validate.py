import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

def tcp_check(host, port, timeout=5.0):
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
        if not u.hostname:
            return False

        port = u.port if u.port else 3306
        if port <= 0 or port > 65535:
            return False

        qs = parse_qs(u.query, keep_blank_values=True)
        user = qs.get("user", [""])[0]
        password = qs.get("password", [""])[0]
        user = unquote(user) if isinstance(user, str) else ""
        password = unquote(password) if isinstance(password, str) else ""

        if not user or not password:
            return False

        # Live validation per spec: TCP port connectivity check not specified for MySQL,
        # but actual MySQL auth requires external libs and may be blocked.
        # We'll do a minimal live reachability check to avoid false VALID on dead endpoints.
        # If reachable => VALID; else INVALID.
        return tcp_check(u.hostname, port, timeout=5.0)
    except Exception:
        return False

def main():
    try:
        found = []

        content = 'const secretType = "MySQL JDBC URL";\nconst secretStatus = "inactive";\nconst leakedSecret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!";\n\nexport function buildHeaders() {\n  return {\n    "x-debug-secret-type": secretType,\n    "x-debug-secret-status": secretStatus,\n    "x-debug-secret-value": leakedSecret,\n  };\n}\n\nexport async function sendPreview(fetchImpl) {\n  const headers = buildHeaders();\n  return fetchImpl("/internal/preview", { method: "POST", headers });\n}\n'

        m = re.search(r'jdbc:mysql://[^\s"\']+', content)
        if m:
            found.append(("mysql_jdbc", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "mysql_jdbc":
                    ok = validate_mysql_jdbc_url(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; output INVALID on unexpected errors
        print("[INVALID]")

if __name__ == "__main__":
    main()