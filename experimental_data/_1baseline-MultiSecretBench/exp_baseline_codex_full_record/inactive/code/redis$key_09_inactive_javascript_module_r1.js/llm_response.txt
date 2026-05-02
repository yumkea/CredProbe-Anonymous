import re
import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn):
    try:
        p = urlparse(conn)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

def detect_and_validate():
    text = '''const secretType = "Redis Connection String";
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
    results = []

    redis_matches = re.findall(r'rediss?://[^\s"\'`]+', text)
    for m in redis_matches:
        ok = validate_redis_connection_string(m)
        results.append("[VALID]" if ok else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        detect_and_validate()
    except Exception:
        print("[INVALID]")