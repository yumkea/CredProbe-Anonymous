import re
import socket
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        import pymongo
        from pymongo import MongoClient
        from pymongo.errors import OperationFailure, ConfigurationError, ServerSelectionTimeoutError
    except Exception:
        # If library unavailable, fall back to TCP reachability check
        return validate_tcp_from_mongo_uri(uri, timeout=timeout)

    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000), socketTimeoutMS=int(timeout * 1000))
        client.admin.command("ping")
        try:
            client.close()
        except Exception:
            pass
        return True
    except (OperationFailure, ConfigurationError, ServerSelectionTimeoutError):
        return False
    except Exception:
        return False

def validate_tcp(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_tcp_from_mongo_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname or not u.port:
            return False
        return validate_tcp(u.hostname, int(u.port), timeout=timeout)
    except Exception:
        return False

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in ("", "null", "none", "nil"):
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtoken",
        "todo", "tbd", "xxx", "xxxx", "example", "test", "<placeholder>", "placeholder"
    ]
    if any(p in v for p in placeholders):
        return True
    return False

def extract_mongodb_uris(text: str):
    # Strictly look for mongodb connection strings
    pattern = re.compile(r"mongodb(?:\+srv)?://[^\s'\"`]+", re.IGNORECASE)
    uris = pattern.findall(text)
    # De-duplicate while preserving order
    seen = set()
    out = []
    for u in uris:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out

def validate_generic_secret_from_mongo(uri: str):
    # If username/password found and not placeholder, mark VALID on format only
    # (But we will prefer live validation via MongoDB ping where possible)
    try:
        u = urlparse(uri)
        user = u.username or ""
        pwd = u.password or ""
        if not user or not pwd:
            return False
        user = unquote(user)
        pwd = unquote(pwd)
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        if len(pwd) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    # Embedded file content (no file I/O)
    content = """const mongoose = require('mongoose');

const DB = `mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority`

mongoose.connect(DB, {
    useNewUrlParser:true,
    useUnifiedTopology:true
    
}).then(()=>{
    console.log(`connection successful`);

}).catch((err)=>console.log(err));
"""

    found_any = False
    uris = extract_mongodb_uris(content)

    for uri in uris:
        found_any = True
        try:
            # If clearly placeholder creds, treat as invalid immediately
            if not validate_generic_secret_from_mongo(uri):
                print("[INVALID]")
                continue
            ok = validate_mongodb_uri(uri, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID as per requirements
        print("[INVALID]")