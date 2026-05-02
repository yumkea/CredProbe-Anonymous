import re
import socket
from urllib.parse import urlparse, unquote

try:
    from pymongo import MongoClient
except Exception:
    MongoClient = None


def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mongodb_uri(uri):
    # Prefer live validation when possible; otherwise structural checks.
    try:
        if not uri.lower().startswith("mongodb://") and not uri.lower().startswith("mongodb+srv://"):
            return False

        if MongoClient is not None:
            try:
                client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
                client.admin.command("ping")
                return True
            except Exception:
                return False

        # Fallback: basic parse + TCP check for host:port URIs (skip unix-socket-only)
        p = urlparse(uri)
        netloc = p.netloc
        if not netloc:
            return False

        # remove userinfo if present
        if "@" in netloc:
            netloc = netloc.split("@", 1)[1]

        # If percent-encoded unix socket present, can't TCP check; accept format if decodes to absolute path
        if "%2F" in netloc.lower():
            decoded = unquote(netloc)
            # handle multiple hosts
            parts = decoded.split(",")
            for part in parts:
                part = part.strip()
                if not part.startswith("/"):
                    return False
            return True

        # Otherwise check at least one reachable host:port (or host default 27017)
        hosts = [h.strip() for h in netloc.split(",") if h.strip()]
        if not hosts:
            return False
        any_host = False
        for h in hosts:
            if not h:
                continue
            if ":" in h:
                host, port = h.rsplit(":", 1)
                if not port.isdigit():
                    continue
            else:
                host, port = h, "27017"
            any_host = True
            if tcp_check(host, port, timeout=5):
                return True
        return any_host and False
    except Exception:
        return False


def validate_generic_password(value):
    try:
        v = (value or "").strip()
        if not v:
            return False
        low = v.lower()
        placeholders = {
            "changeme", "change_me", "your_password_here", "yourpass", "your_pass",
            "yourpassword", "password", "pass", "pwd", "xxx", "xxxx", "xxxxx",
            "todo", "<placeholder>", "example", "test", "testpass", "testpassword"
        }
        if low in placeholders:
            return False
        if len(v) < 3:
            return False
        return True
    except Exception:
        return False


def main():
    findings = []

    # Embedded values extracted from the provided file content
    mongodb_uris = [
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

    # Detect & validate MongoDB connection strings
    for uri in mongodb_uris:
        ok = validate_mongodb_uri(uri)
        findings.append(ok)

    # Detect & validate generic secrets from auth.password fields present in file
    passwords = ["foo", "bar", "TestPass124!"]
    for pw in passwords:
        findings.append(validate_generic_password(pw))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid for a single item if something unexpected happens
        print("[INVALID]")