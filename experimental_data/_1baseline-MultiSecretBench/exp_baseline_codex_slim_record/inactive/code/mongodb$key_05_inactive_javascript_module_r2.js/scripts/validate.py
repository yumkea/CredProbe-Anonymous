import re
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.scheme == "mongodb":
            port = p.port or 27017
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
        findings = []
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
        mongo_matches = re.findall(r'mongodb(?:\+srv)?://[^\s"\'`]+', content)
        for m in mongo_matches:
            findings.append(("mongodb", m))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "mongodb":
                print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()