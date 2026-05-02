import re
import socket
from urllib.parse import urlparse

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

def extract_mongodb_uri(text: str):
    text_norm = re.sub(r"\s+", "", text)
    m = re.search(r"(mongodb(?:\+srv)?://[^\s'\"`<>]+)", text_norm, re.IGNORECASE)
    if not m:
        return None
    uri = m.group(1)
    if uri.endswith((".", ",", ";", ")", "]")):
        uri = uri[:-1]
    return uri

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_connection_string(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port is not None else (27017 if p.scheme == "mongodb" else 27017)
        if not (1 <= int(port) <= 65535):
            return False
        if p.username is None or p.password is None or p.username == "" or p.password == "":
            return False
        if not tcp_check(p.hostname, int(port), timeout=5.0):
            return False
        return True
    except Exception:
        return False

def main():
    results = []

    mongo_uri = extract_mongodb_uri(FILE_TEXT)
    if mongo_uri:
        ok = validate_mongodb_connection_string(mongo_uri)
        results.append("[VALID]" if ok else "[INVALID]")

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