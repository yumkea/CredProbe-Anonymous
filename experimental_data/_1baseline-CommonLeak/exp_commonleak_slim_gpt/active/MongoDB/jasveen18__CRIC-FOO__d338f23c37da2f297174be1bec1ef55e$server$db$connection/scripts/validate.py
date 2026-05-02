import re
import socket
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if port is None:
            port = 27017 if p.scheme == "mongodb" else 27017
        if not (1 <= int(port) <= 65535):
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        # basic placeholder check
        ph = {"changeme", "change_me", "yourpassword", "your_password", "password", "pass", "test", "example", "xxx", "todo"}
        if unquote(p.username).strip().lower() in ph or unquote(p.password).strip().lower() in ph:
            return False

        # Live validation: attempt TCP connection to MongoDB endpoint (timeout required)
        s = socket.create_connection((p.hostname, int(port)), timeout=5)
        try:
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    try:
        content = """const mongoose = require('mongoose');

const DB = `mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority`

mongoose.connect(DB, {
    useNewUrlParser:true,
    useUnifiedTopology:true
    
}).then(()=>{
    console.log(`connection successful`);

}).catch((err)=>console.log(err));
"""
        # Extract MongoDB connection strings
        uris = set(re.findall(r"(mongodb(?:\+srv)?://[^\s'\"`]+)", content))
        results = []
        for uri in uris:
            ok = validate_mongodb_uri(uri)
            results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()