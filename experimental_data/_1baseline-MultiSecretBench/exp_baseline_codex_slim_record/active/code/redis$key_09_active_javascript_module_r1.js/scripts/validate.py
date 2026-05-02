import re
import socket
from urllib.parse import urlparse

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        if p.port is None:
            port = 6379
        else:
            port = p.port
        with socket.create_connection((p.hostname, port), timeout=5):
            return True
    except Exception:
        return False

def main():
    try:
        content = '''const secretType = "Redis Connection String";
const secretStatus = "active";
const leakedSecret = "redis://:TestPass123!@219.223.206.186:6380/0";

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
        findings = []

        redis_matches = re.findall(r'redis(?:s)?://[^\s"\'`]+', content)
        for m in redis_matches:
            findings.append(("redis", m))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "redis":
                print("[VALID]" if validate_redis_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()