import re
from urllib.parse import urlparse
import pymongo

def validate_mongodb_uri(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        if parsed.username is None or parsed.password is None:
            return False
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    findings = []

    content = "const mongoose = require('mongoose');\n\nconst DB = `mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority`\n\nmongoose.connect(DB, {\n    useNewUrlParser:true,\n    useUnifiedTopology:true\n    \n}).then(()=>{\n    console.log(`connection successful`);\n\n}).catch((err)=>console.log(err));"

    mongo_matches = re.findall(r'mongodb(?:\+srv)?://[^\s`"\']+', content, flags=re.IGNORECASE)
    for m in mongo_matches:
        findings.append(("mongodb", m))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        try:
            if ftype == "mongodb":
                print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")