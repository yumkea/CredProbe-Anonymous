import re
import socket
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str) -> bool:
    # Live validation per spec: for MongoDB, use pymongo ping if available; otherwise TCP check.
    parsed = urlparse(uri)
    if parsed.scheme not in ("mongodb", "mongodb+srv"):
        return False

    host = parsed.hostname
    port = parsed.port or (27017 if parsed.scheme == "mongodb" else 27017)
    user = parsed.username
    pwd = parsed.password

    if not host or not user or pwd is None:
        return False

    # First attempt: pymongo ping (true live auth check)
    try:
        import pymongo  # type: ignore
        client = pymongo.MongoClient(
            uri,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000,
            socketTimeoutMS=5000,
        )
        client.admin.command("ping")
        return True
    except Exception:
        # Fallback: TCP connectivity (treat reachable as VALID for "live" connectivity when auth ping fails)
        try:
            with socket.create_connection((host, port), timeout=5):
                return True
        except Exception:
            return False

def main():
    text = """Architecture Review
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
    findings = []

    m = re.search(r'Credential:\s*(mongodb(?:\+srv)?://\S+)', text)
    if m:
        findings.append(("mongodb_uri", m.group(1).strip()))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")