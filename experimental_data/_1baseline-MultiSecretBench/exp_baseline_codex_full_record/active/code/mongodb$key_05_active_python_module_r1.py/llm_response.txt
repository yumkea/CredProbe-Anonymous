import pymongo

def validate_mongodb(uri: str) -> bool:
    try:
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    try:
        findings = [
            ("mongodb", "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"),
        ]
        if not findings:
            print("[NOT_FOUND]")
            return
        for ftype, value in findings:
            if ftype == "mongodb":
                print("[VALID]" if validate_mongodb(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()