import re
import sys
import socket
from urllib.parse import urlparse, unquote

try:
    import pymongo
except Exception:
    pymongo = None

FILE_TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can
verify the integration: mongodb://testuser:TestPass1
24!@219.223.206.186:27018/?authSource=admin
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

def safe_print(label):
    sys.stdout.write(label + "\n")

def extract_mongodb_uris(text):
    t = re.sub(r"(mongodb\+srv://[^\s]+|mongodb://[^\s]+)", lambda m: m.group(0).replace("\n", ""), text, flags=re.I)
    uris = re.findall(r"\b(mongodb\+srv://[^\s]+|mongodb://[^\s]+)\b", t, flags=re.I)
    cleaned = []
    for u in uris:
        u = u.strip().strip(").,;\"'")
        if u.lower().startswith("mongodb://") or u.lower().startswith("mongodb+srv://"):
            cleaned.append(u)
    out = []
    seen = set()
    for u in cleaned:
        if u not in seen:
            out.append(u)
            seen.add(u)
    return out

def tcp_reachable(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if not host:
            return False
        if not tcp_reachable(host, port, timeout=5.0):
            return False

        if pymongo is None:
            return False

        try:
            client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    findings = []

    for uri in extract_mongodb_uris(FILE_TEXT):
        findings.append(("mongodb_uri", uri))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb(value)
                safe_print("[VALID]" if ok else "[INVALID]")
            else:
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")