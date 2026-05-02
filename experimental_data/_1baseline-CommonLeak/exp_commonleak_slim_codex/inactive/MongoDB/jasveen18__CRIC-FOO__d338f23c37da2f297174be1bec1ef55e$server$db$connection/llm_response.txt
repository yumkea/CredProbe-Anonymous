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

if __name__ == "__main__":
    try:
        content = r"""const mongoose = require('mongoose');

const DB = `mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority`

mongoose.connect(DB, {
    useNewUrlParser:true,
    useUnifiedTopology:true
    
}).then(()=>{
    console.log(`connection successful`);

}).catch((err)=>console.log(err));"""
        mongo_uris = re.findall(r'mongodb(?:\+srv)?://[^\s\'"`]+', content)
        if not mongo_uris:
            print("[NOT_FOUND]")
        else:
            for uri in mongo_uris:
                print("[VALID]" if validate_mongodb_uri(uri) else "[INVALID]")
    except Exception:
        print("[INVALID]")