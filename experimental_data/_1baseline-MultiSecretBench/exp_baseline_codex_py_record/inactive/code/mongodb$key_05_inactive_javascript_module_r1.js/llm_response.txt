import re
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.scheme == "mongodb":
            port = p.port if p.port else 27017
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            try:
                s.connect((p.hostname, port))
            finally:
                s.close()
        if p.username is None or p.password is None:
            return False
        if len(p.username.strip()) == 0 or len(p.password.strip()) == 0:
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    text = '''const secretType = "MongoDB Connection String";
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
    mongo_matches = re.findall(r'mongodb(?:\+srv)?://[^\s"\'`]+', text)
    for m in mongo_matches:
        if validate_mongodb_uri(m):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")