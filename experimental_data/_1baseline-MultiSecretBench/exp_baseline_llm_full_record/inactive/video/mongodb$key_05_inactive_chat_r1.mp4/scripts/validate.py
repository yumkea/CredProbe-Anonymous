import re
import socket
from urllib.parse import urlparse, unquote

def safe_tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def parse_mongo_uri(uri):
    p = urlparse(uri)
    if p.scheme not in ("mongodb", "mongodb+srv"):
        return None
    host = p.hostname
    port = p.port if p.port is not None else (27017 if p.scheme == "mongodb" else 27017)
    user = unquote(p.username) if p.username is not None else None
    pwd = unquote(p.password) if p.password is not None else None
    return {"host": host, "port": port, "username": user, "password": pwd}

def validate_mongo(uri):
    try:
        info = parse_mongo_uri(uri)
        if not info or not info["host"] or not info["port"] or not info["username"] or info["password"] is None:
            return False

        try:
            from pymongo import MongoClient
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            try:
                client.admin.command("ping")
                return True
            finally:
                try:
                    client.close()
                except Exception:
                    pass
        except Exception:
            return safe_tcp_check(info["host"], int(info["port"]), timeout=5.0)
    except Exception:
        return False

def extract_mongo_uris(text):
    # Prefer well-formed URIs: mongodb://user:pass@host:port/...
    # Handle accidental whitespace split between password and host by repairing.
    candidates = set()

    # direct URIs
    for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s<>"\'`]+', text):
        candidates.add(m.group(0).rstrip(").,;]"))

    # repair pattern: mongodb://user:pass <stuff>@host:port/...
    repair = re.compile(
        r'\bmongodb://(?P<u>[^:\s/]+):(?P<p1>[^\s@/]+)\s+(?P<p2>[^\s@/]+)@(?P<h>[\w\.\-]+):(?P<port>\d{2,5})(?P<path>/[^\s<>"\'`]*)?'
    )
    for m in repair.finditer(text):
        u = m.group("u")
        p = m.group("p1") + m.group("p2")
        h = m.group("h")
        port = m.group("port")
        path = m.group("path") or ""
        candidates.add(f"mongodb://{u}:{p}@{h}:{port}{path}")

    # another repair: mongodb://user:pass\n<rest>@host...
    repair2 = re.compile(
        r'\bmongodb://(?P<u>[^:\s/]+):(?P<p1>[^\s@/]+)\s*(?P<p2>[^\s@/]+)@(?P<h>[\w\.\-]+):(?P<port>\d{2,5})(?P<path>/[^\s<>"\'`]*)?',
        re.MULTILINE
    )
    for m in repair2.finditer(text):
        u = m.group("u")
        p = m.group("p1") + m.group("p2")
        h = m.group("h")
        port = m.group("port")
        path = m.group("path") or ""
        candidates.add(f"mongodb://{u}:{p}@{h}:{port}{path}")

    # Keep only those that parse and include host/user/pass
    out = []
    for c in candidates:
        info = parse_mongo_uri(c)
        if info and info["host"] and info["username"] and info["password"] is not None:
            out.append(c)
    # deterministic order
    out.sort()
    return out

FILE_TEXT = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1
"""

"""plaintext
M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1
"""

"""
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1 24!@219.223.206.186:27018/?authSource=admin
"""

"""I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1
24!@219.223.206.186:27018/?authSource=admin
"""

"""
I am updating the rollout checklist now.

Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.
"""

"""I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Mina
I see it. Marking this sample as inactive for QA labeling.
"""

"""markdown
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1 24!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

def main():
    try:
        uris = extract_mongo_uris(FILE_TEXT)
        if not uris:
            print("[NOT_FOUND]")
            return
        for uri in uris:
            ok = False
            try:
                ok = validate_mongo(uri)
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()