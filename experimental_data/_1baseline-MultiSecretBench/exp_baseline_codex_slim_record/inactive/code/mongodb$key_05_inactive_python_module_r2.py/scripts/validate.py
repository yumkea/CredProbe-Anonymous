import re
import sys
from urllib.parse import urlparse

try:
    leaked_secret = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    results = []

    mongo_pattern = re.compile(r"^mongodb(\+srv)?://")
    if mongo_pattern.match(leaked_secret):
        try:
            import pymongo
            client = pymongo.MongoClient(leaked_secret, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            results.append("[VALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)
except Exception:
    print("[INVALID]")
    sys.exit(0)