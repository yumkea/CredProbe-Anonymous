import re
from urllib.parse import urlparse
import socket

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else 6379
        if not (1 <= port <= 65535):
            return False
        if p.password is None or p.password == "":
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = '''const secretType = "Redis Connection String";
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
        found = []

        redis_urls = re.findall(r'redis(?:s)?://[^\s"\'`]+', content)
        for u in redis_urls:
            found.append(("redis", u))

        if not found:
            print("[NOT_FOUND]")
            return

        for t, v in found:
            if t == "redis":
                print("[VALID]" if validate_redis_url(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()