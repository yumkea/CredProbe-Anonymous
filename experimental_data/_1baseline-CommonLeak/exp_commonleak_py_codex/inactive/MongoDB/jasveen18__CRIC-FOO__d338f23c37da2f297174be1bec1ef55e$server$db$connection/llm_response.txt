import re
from urllib.parse import urlparse
import pymongo

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        parsed = urlparse(uri)
        if not parsed.scheme or not parsed.netloc:
            return False
        if "@" not in parsed.netloc:
            return False
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    findings = []
    try:
        file_text = """const mongoose = require('mongoose');

const DB = `mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority`

mongoose.connect(DB, {
    useNewUrlParser:true,
    useUnifiedTopology:true
    
}).then(()=>{
    console.log(`connection successful`);

}).catch((err)=>console.log(err));
"""
        mongodb_uris = re.findall(r'mongodb(?:\+srv)?:\/\/[^\s`\'"]+', file_text)
        for uri in mongodb_uris:
            findings.append(validate_mongodb_uri(uri))
        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        if not findings:
            print("[INVALID]")
        else:
            for _ in findings:
                print("[INVALID]")