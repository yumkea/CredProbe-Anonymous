import re
import socket
from urllib.parse import urlparse, unquote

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
        if not tcp_check(p.hostname, port, timeout=5):
            return False
        return True
    except Exception:
        return False

def detect_mongodb_uris(text):
    uris = []
    for m in re.finditer(r"\bmongodb(?:\+srv)?://[^\s'\"`]+", text):
        uris.append(m.group(0).rstrip(");,"))
    return uris

def main():
    try:
        file_text = """const mongoose = require('mongoose');

const DB = `mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority`

mongoose.connect(DB, {
    useNewUrlParser:true,
    useUnifiedTopology:true
    
}).then(()=>{
    console.log(`connection successful`);

}).catch((err)=>console.log(err));
"""
        found_any = False
        outputs = []

        mongo_uris = detect_mongodb_uris(file_text)
        for uri in mongo_uris:
            found_any = True
            ok = validate_mongodb_uri(uri)
            outputs.append("[VALID]" if ok else "[INVALID]")

            # Also treat embedded user/pass as generic secrets (format/placeholder check only)
            try:
                p = urlparse(uri)
                if p.username is not None and p.password is not None:
                    user = unquote(p.username)
                    pwd = unquote(p.password)
                    def is_placeholder(v):
                        v2 = v.strip().lower()
                        return v2 in ("", "changeme", "change_me", "your_password_here", "your_pass_here", "yourpassword", "password", "pass", "pwd", "test", "example", "xxx", "todo", "<placeholder>")
                    # username
                    found_any = True
                    outputs.append("[INVALID]" if is_placeholder(user) or len(user) < 1 else "[VALID]")
                    # password
                    found_any = True
                    outputs.append("[INVALID]" if is_placeholder(pwd) or len(pwd) < 8 else "[VALID]")
            except Exception:
                # On parsing error, mark invalid for this additional validation without crashing
                outputs.append("[INVALID]")
                outputs.append("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)
    except Exception:
        # Must not crash; treat as invalid evidence rather than erroring out
        print("[INVALID]")

if __name__ == "__main__":
    main()