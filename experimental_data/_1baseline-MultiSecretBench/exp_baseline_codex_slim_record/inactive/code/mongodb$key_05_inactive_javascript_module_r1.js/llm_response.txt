import re
from urllib.parse import urlparse, parse_qs
import socket

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        parsed = urlparse(uri)
        if not parsed.scheme or not parsed.hostname:
            return False
        if parsed.username is None or parsed.password is None:
            return False
        if parsed.username.strip() == "" or parsed.password.strip() == "":
            return False
        if parsed.port is None:
            port = 27017
        else:
            port = parsed.port
        try:
            s = socket.create_connection((parsed.hostname, port), timeout=5)
            s.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    results = []
    try:
        content = '''const secretType = "MongoDB Connection String";
const secretStatus = "inactive";
const leakedSecret = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin";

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
        mongodb_uris = re.findall(r'mongodb(?:\+srv)?://[^\s"\'`]+', content)
        for uri in mongodb_uris:
            if validate_mongodb_uri(uri):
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
    try:
        main()
    except Exception:
        print("[INVALID]")