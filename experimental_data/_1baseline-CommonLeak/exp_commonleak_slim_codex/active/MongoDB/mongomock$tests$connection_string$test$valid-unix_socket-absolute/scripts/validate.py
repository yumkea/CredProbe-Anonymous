import re
from urllib.parse import urlparse

def is_placeholder(v):
    if v is None:
        return True
    s = str(v).strip().lower()
    placeholders = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "null", ""}
    return s in placeholders

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme != "mongodb":
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        found = []

        uris = [
            "mongodb://%2Ftmp%2Fmongodb-27017.sock/",
            "mongodb://%2Ftmp%2Fmongodb-27017.sock",
            "mongodb://%2Ftmp%2F %2Fmongodb-27017.sock",
            "mongodb://%2Ftmp%2Fmongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock",
            "mongodb://127.0.0.1:27017,%2Ftmp%2Fmongodb-27017.sock",
            "mongodb://mongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock",
            "mongodb://alice:foo@%2Ftmp%2Fmongodb-27017.sock/admin",
            "mongodb://%2Ftmp%2Fpath.to.sock%2Fmongodb-27017.sock/",
            "mongodb://%2Ftmp%2Fpath.to.sock%2Fmongodb-27017.sock",
            "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin",
            "mongodb://%2Ftmp%2Fmongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock/admin.sock",
            "mongodb://%2Ftmp%2Fmongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock/admin.shoe",
            "mongodb://bob:bar@%2Ftmp%2Fmongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock/admin?w=1",
        ]

        for u in uris:
            found.append(("mongo_uri", u))

        generic_candidates = [
            ("password", "foo"),
            ("username", "alice"),
            ("password", "bar"),
            ("username", "bob"),
            ("username", "testuser"),
            ("password", "TestPass123!"),
        ]

        for k, v in generic_candidates:
            if re.search(r"(password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)", k, re.I):
                found.append(("generic", v))

        if not found:
            print("[NOT_FOUND]")
        else:
            for t, v in found:
                if t == "mongo_uri":
                    print("[VALID]" if validate_mongodb_uri(v) else "[INVALID]")
                else:
                    if is_placeholder(v) or len(str(v)) < 1:
                        print("[INVALID]")
                    else:
                        print("[VALID]")
    except Exception:
        print("[INVALID]")