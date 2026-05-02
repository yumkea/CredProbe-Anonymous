import re
import socket
import base64
from urllib.parse import urlparse, unquote

FILE_TEXT = """module.exports = {
    MONGODB: 'mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority',
    SECRET_KEY: 'some very secret key'
}
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
    "your_secret_here", "yourpassword", "your_password", "password", "passwd", "pwd",
    "example", "test", "testing", "demo", "todo", "tbd", "null", "none", "<placeholder>",
    "xxx", "xxxx", "secret", "token", "apikey", "api_key", "key"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").strip()
    vlow = v.lower()
    if vlow in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[xX\*]{4,}", v):
        return True
    if "your " in vlow:
        return True
    return False

def validate_generic_secret(val: str) -> bool:
    v = val.strip()
    if len(v) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if not host:
            return False
        if not tcp_reachable(host, port, timeout=5.0):
            return False

        # Optional: try real ping if pymongo is available and connection is plausible.
        try:
            import pymongo  # allowed
            from pymongo.errors import PyMongoError
            client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            try:
                client.admin.command("ping")
                return True
            except PyMongoError:
                return False
            finally:
                try:
                    client.close()
                except Exception:
                    pass
        except Exception:
            # If pymongo fails to import/use, fall back to connectivity only
            return True
    except Exception:
        return False

def extract_single_quoted_value(key: str, text: str):
    m = re.search(r"\b" + re.escape(key) + r"\s*:\s*'([^']*)'", text)
    return m.group(1) if m else None

def main():
    results = []

    mongodb_uri = extract_single_quoted_value("MONGODB", FILE_TEXT)
    if mongodb_uri:
        try:
            results.append("[VALID]" if validate_mongodb_uri(mongodb_uri) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    secret_key = extract_single_quoted_value("SECRET_KEY", FILE_TEXT)
    if secret_key:
        try:
            results.append("[VALID]" if validate_generic_secret(secret_key) else "[INVALID]")
        except Exception:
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
        # Must not crash; output INVALID for unexpected issues
        try:
            print("[INVALID]")
        except Exception:
            pass