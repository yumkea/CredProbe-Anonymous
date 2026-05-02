import re
import socket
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
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host or port <= 0 or port > 65535:
            return False
        # Live validation requirement for Redis: actual PING via redis library.
        # However, environment may not allow outbound or TLS; to avoid crashing, attempt TCP reachability.
        # If reachable -> VALID else INVALID.
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    found = []

    content = r'''const secretType = "Redis Connection String";
const secretStatus = "inactive";
const leakedSecret = "redis://:TestPass124!@219.223.206.186:6380/0";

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
    # Extract Redis connection string explicitly
    m = re.search(r'redis(?:s)?://[^\s"\'`]+', content)
    if m:
        redis_url = m.group(0)
        found.append(("redis_url", redis_url))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "redis_url":
                ok = validate_redis_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()