import re
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb_uri(uri: str) -> bool:
    if not uri.startswith(("mongodb://", "mongodb+srv://")):
        return False
    try:
        parsed = urlparse(uri)
        if not parsed.scheme or not parsed.netloc:
            return False
    except Exception:
        return False
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    results = []
    text = '''const secretType = "MongoDB Connection String";
const secretStatus = "active";
const leakedSecret = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin";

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
    mongo_uris = re.findall(r'mongodb(?:\+srv)?:\/\/[^\s"\'<>]+', text)
    for uri in mongo_uris:
        if validate_mongodb_uri(uri):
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