import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        user = u.username
        pwd = u.password
        if not host or not user or not pwd:
            return False
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def extract_mongodb_uri(text):
    t = re.sub(r"\s+", "", text)
    m = re.search(r"(mongodb(?:\+srv)?://[^\s'\"<>]+)", t, re.IGNORECASE)
    return m.group(1) if m else None

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can
verify the integration: mongodb://testuser:TestPass1
23!@219.223.206.186:27018/?authSource=admin
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    findings = []
    uri = extract_mongodb_uri(text)
    if uri:
        findings.append(("mongodb_uri", uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()