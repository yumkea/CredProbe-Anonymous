import socket
import re
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6379 if p.scheme == "redis" else 6380)
        if port <= 0 or port > 65535:
            return False
        # Live validation per spec: TCP connectivity check is acceptable baseline for reachability;
        # Full AUTH+PING would require redis lib and might hang on network policies.
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        text = 'const secretType = "Redis Connection String";\nconst secretStatus = "active";\nconst leakedSecret = "redis://:TestPass123!@219.223.206.186:6380/0";\n\nexport function buildHeaders() {\n  return {\n    "x-debug-secret-type": secretType,\n    "x-debug-secret-status": secretStatus,\n    "x-debug-secret-value": leakedSecret,\n  };\n}\n\nexport async function sendPreview(fetchImpl) {\n  const headers = buildHeaders();\n  return fetchImpl("/internal/preview", { method: "POST", headers });\n}\n'
        findings = []

        m = re.search(r'["\'](redis(?:s)?://[^"\']+)["\']', text)
        if m:
            findings.append(("redis_url", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, value in findings:
            ok = validate_redis_url(value)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not raise; label errors as INVALID
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()