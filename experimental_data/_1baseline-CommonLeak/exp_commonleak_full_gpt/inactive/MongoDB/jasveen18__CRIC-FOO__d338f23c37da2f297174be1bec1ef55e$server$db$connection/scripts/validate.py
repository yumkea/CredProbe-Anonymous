import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if not (1 <= int(port) <= 65535):
            return False
        if p.username is None or p.password is None:
            return False
        return tcp_check(p.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    try:
        text = r"""const mongoose = require('mongoose');

const DB = `mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority`

mongoose.connect(DB, {
    useNewUrlParser:true,
    useUnifiedTopology:true
    
}).then(()=>{
    console.log(`connection successful`);

}).catch((err)=>console.log(err));
"""
        found = []

        # MongoDB connection string(s)
        for m in re.finditer(r'\b(mongodb(?:\+srv)?://[^\s`"\']+)', text):
            found.append(("mongodb_uri", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "mongodb_uri":
                    ok = validate_mongodb_uri(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not raise; output INVALID instead of crashing
        print("[INVALID]")

if __name__ == "__main__":
    main()