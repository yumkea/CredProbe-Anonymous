import re
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb_uri(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        if parsed.username is None or parsed.password is None:
            return False
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    results = []
    content = "const mongoose = require('mongoose');\n\nconst DB = `mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority`\n\nmongoose.connect(DB, {\n    useNewUrlParser:true,\n    useUnifiedTopology:true\n    \n}).then(()=>{\n    console.log(`connection successful`);\n\n}).catch((err)=>console.log(err));\n"

    mongo_pattern = re.compile(r"mongodb(?:\+srv)?://[^\s'\"`]+")
    uris = mongo_pattern.findall(content)

    for uri in uris:
        if validate_mongodb_uri(uri):
            results.append("[VALID]")
        else:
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
        print("[INVALID]")