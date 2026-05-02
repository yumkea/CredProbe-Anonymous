import re
from urllib.parse import urlparse, parse_qs
from pymongo import MongoClient

def validate_mongodb_uri(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        if parsed.scheme == "mongodb":
            if parsed.port is None:
                port = 27017
            else:
                port = parsed.port
            if port <= 0 or port > 65535:
                return False

        username = parsed.username
        password = parsed.password
        if username is None or password is None or username == "" or password == "":
            return False

        qs = parse_qs(parsed.query or "")
        auth_source = qs.get("authSource", ["admin"])[0]

        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        db = client[auth_source] if auth_source else client["admin"]
        db.command("connectionStatus")
        client.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        matches = re.findall(r'mongodb(?:\+srv)?://[^\s"\']+', content)
        if not matches:
            print("[NOT_FOUND]")
        else:
            for m in matches:
                if validate_mongodb_uri(m):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")