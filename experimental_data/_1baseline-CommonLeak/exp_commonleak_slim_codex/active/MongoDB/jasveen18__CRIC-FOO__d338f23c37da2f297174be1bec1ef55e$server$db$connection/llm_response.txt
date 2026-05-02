import re
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb(uri: str) -> str:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return "[INVALID]"
        if not parsed.hostname:
            return "[INVALID]"
        try:
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            client.close()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    results = []
    try:
        content = "const mongoose = require('mongoose');\n\nconst DB = `mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority`\n\nmongoose.connect(DB, {\n    useNewUrlParser:true,\n    useUnifiedTopology:true\n    \n}).then(()=>{\n    console.log(`connection successful`);\n\n}).catch((err)=>console.log(err));"
        mongo_uris = re.findall(r'mongodb(?:\+srv)?://[^\s`\'"]+', content)
        for uri in mongo_uris:
            results.append(validate_mongodb(uri))
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")