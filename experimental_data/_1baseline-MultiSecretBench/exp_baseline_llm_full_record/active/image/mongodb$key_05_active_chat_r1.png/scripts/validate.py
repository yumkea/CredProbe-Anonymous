import re
import socket
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    p = urlparse(uri)
    if p.scheme not in ("mongodb", "mongodb+srv"):
        return False
    if not p.hostname:
        return False
    port = p.port or (27017 if p.scheme == "mongodb" else 27017)
    try:
        with socket.create_connection((p.hostname, port), timeout=timeout):
            return True
    except Exception:
        return False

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
    found_any = False
    outputs = []

    # Reconstruct split MongoDB URI across newline as in the provided content
    m = re.search(r"(mongodb\+srv://|mongodb://)([^\s]+)\s*\n\s*([^\s]+)", text, re.IGNORECASE)
    if m:
        candidate = (m.group(1) + m.group(2) + m.group(3)).strip()
        if candidate.lower().startswith("mongodb://") or candidate.lower().startswith("mongodb+srv://"):
            found_any = True
            try:
                # Basic parse checks (user/pass present, host present)
                p = urlparse(candidate)
                user = unquote(p.username) if p.username else ""
                pwd = unquote(p.password) if p.password else ""
                host_ok = bool(p.hostname)
                if not (user and pwd and host_ok):
                    outputs.append("[INVALID]")
                else:
                    # Live validation per spec: TCP reachability check for DB categories if full auth not required
                    outputs.append("[VALID]" if validate_mongodb_uri(candidate) else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")