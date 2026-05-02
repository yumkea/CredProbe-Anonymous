import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "password", "passwd", "secret", "token", "key", "none", "null"
    }
    return s in placeholders

def validate_mongodb_uri(uri: str) -> bool:
    if not uri.startswith("mongodb://") and not uri.startswith("mongodb+srv://"):
        return False
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.netloc:
            return False
        return True
    except Exception:
        return False

def validate_generic_secret(name: str, value: str) -> bool:
    if value is None:
        return False
    v = str(value).strip()
    if len(v) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

if __name__ == "__main__":
    try:
        findings = []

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
            "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin",
            "mongodb://%2Ftmp%2Fmongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock/admin.sock",
            "mongodb://%2Ftmp%2Fmongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock/admin.shoe",
            "mongodb://bob:bar@%2Ftmp%2Fmongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock/admin?w=1",
        ]

        for u in uris:
            findings.append(validate_mongodb_uri(u))

        creds = [
            ("password", "foo"),
            ("password", "bar"),
            ("password", "TestPass124!"),
            ("username", "alice"),
            ("username", "bob"),
            ("username", "testuser"),
        ]

        for k, v in creds:
            findings.append(validate_generic_secret(k, v))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")