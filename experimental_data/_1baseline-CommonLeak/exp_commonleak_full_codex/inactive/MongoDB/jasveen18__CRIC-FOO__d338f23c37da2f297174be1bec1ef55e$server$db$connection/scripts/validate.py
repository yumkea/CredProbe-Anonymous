import re
from urllib.parse import urlparse
import pymongo

def validate_mongodb_uri(uri: str) -> bool:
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
    try:
        content = """const mongoose = require('mongoose');

const DB = `mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority`

mongoose.connect(DB, {
    useNewUrlParser:true,
    useUnifiedTopology:true
    
}).then(()=>{
    console.log(`connection successful`);

}).catch((err)=>console.log(err));
"""
        found = []

        mongo_pattern = re.compile(r'mongodb(?:\+srv)?:\/\/[^\s`"\'<>]+', re.IGNORECASE)
        for m in mongo_pattern.finditer(content):
            found.append(("mongodb", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, value in found:
            if typ == "mongodb":
                print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()