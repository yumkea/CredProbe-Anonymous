import re
import socket
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str) -> bool:
    p = urlparse(uri)
    if p.scheme not in ("mongodb", "mongodb+srv"):
        return False
    host = p.hostname
    port = p.port or (27017 if p.scheme == "mongodb" else 27017)
    if not host:
        return False
    try:
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

def main():
    try:
        text = """Mina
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
        compact = re.sub(r"\s+", "", text)
        found_any = False

        m = re.search(r"(mongodb(?:\+srv)?://[^\s]+)", compact, re.IGNORECASE)
        if m:
            found_any = True
            uri = m.group(1)

            # Basic parse/format checks
            ok_format = True
            try:
                p = urlparse(uri)
                if p.scheme not in ("mongodb", "mongodb+srv") or not p.hostname:
                    ok_format = False
                user = unquote(p.username or "")
                pwd = unquote(p.password or "")
                if not user or not pwd:
                    ok_format = False
            except Exception:
                ok_format = False

            if not ok_format:
                print("[INVALID]")
                return

            # Live validation (reachability to host:port)
            if validate_mongodb_uri(uri):
                print("[VALID]")
            else:
                print("[INVALID]")
            return

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()