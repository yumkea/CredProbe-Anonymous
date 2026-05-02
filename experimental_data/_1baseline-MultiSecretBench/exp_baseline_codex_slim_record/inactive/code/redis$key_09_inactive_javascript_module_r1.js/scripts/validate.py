import re
from urllib.parse import urlparse
import socket

def validate_redis_conn(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else 6379
        with socket.create_connection((p.hostname, port), timeout=5):
            return True
    except Exception:
        return False

def main():
    results = []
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
        redis_matches = re.findall(r'redis(?:s)?://[^\s"\'`]+', content)
        if redis_matches:
            for uri in redis_matches:
                if validate_redis_conn(uri):
                    results.append("[VALID]")
                else:
                    results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()