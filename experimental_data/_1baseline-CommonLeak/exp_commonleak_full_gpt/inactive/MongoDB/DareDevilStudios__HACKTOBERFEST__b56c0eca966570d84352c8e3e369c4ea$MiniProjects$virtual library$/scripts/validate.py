import re
import sys
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str, timeout: int = 5) -> bool:
    try:
        import pymongo
        from pymongo import MongoClient
    except Exception:
        return False

    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False

        client = MongoClient(uri, serverSelectionTimeoutMS=timeout * 1000, connectTimeoutMS=timeout * 1000, socketTimeoutMS=timeout * 1000)
        try:
            client.admin.command("ping")
            return True
        finally:
            try:
                client.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    labels = []
    try:
        content = "DATABASE=mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin\n# DATABASE=mongodb://localhost/librain_db\n"
        # Extract MongoDB URIs not commented out
        uris = []
        for line in content.splitlines():
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            m = re.search(r"(mongodb(?:\+srv)?://[^\s#]+)", s)
            if m:
                uris.append(m.group(1))

        # Validate each found secret/PII
        for uri in uris:
            ok = validate_mongodb_uri(uri, timeout=5)
            labels.append("[VALID]" if ok else "[INVALID]")

        if not labels:
            print("[NOT_FOUND]")
        else:
            for lab in labels:
                print(lab)
    except Exception:
        # Must not crash; mark as invalid attempt if something unexpected happens
        if not labels:
            print("[INVALID]")
        else:
            for _ in labels:
                print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)