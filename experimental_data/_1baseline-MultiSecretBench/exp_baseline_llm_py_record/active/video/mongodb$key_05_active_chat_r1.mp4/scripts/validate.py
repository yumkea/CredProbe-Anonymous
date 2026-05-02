import re
import socket
from urllib.parse import urlparse, unquote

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

        # mongodb+srv would require DNS; treat as format-only here
        if u.scheme == "mongodb+srv":
            return True

        host = u.hostname
        port = u.port or 27017
        if not host:
            return False

        user = unquote(u.username) if u.username else None
        pwd = unquote(u.password) if u.password else None
        if user is not None and pwd is None:
            return False

        # Live validation per rules: TCP connectivity check for MongoDB (ping requires pymongo and creds)
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def extract_mongodb_uris(text):
    uris = set()
    # Capture typical mongo URI forms without whitespace
    for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s\'"`<>]+', text):
        uris.add(m.group(0).rstrip(').,;'))
    return sorted(uris)

def main():
    try:
        file_text = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1
"""

```plaintext
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1
```

```
Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1 23!@219.223.206.186:27018/?authSource=admin
```

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1
23!@219.223.206.186:27018/?authSource=admin

```
I am updating the rollout checklist now.

Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as active for QA labeling.
```

I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Mina
I see it. Marking this sample as active for QA labeling.

```markdown
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1 23!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
```"""
        uris = extract_mongodb_uris(file_text)

        # Also reconstruct a split credential pattern that appears with whitespace inside password
        # Pattern: mongodb://user:Pass<space>more@host:port/...
        split_pat = re.compile(r'\bmongodb://([A-Za-z0-9._-]+):([^\s@]+)\s+([^\s@]+)@([0-9.]+):(\d+)(/[^\s\'"`<>]*)?')
        for m in split_pat.finditer(file_text):
            user = m.group(1)
            pw = m.group(2) + m.group(3)
            host = m.group(4)
            port = m.group(5)
            path = m.group(6) or ""
            uris.append(f"mongodb://{user}:{pw}@{host}:{port}{path}")

        # Deduplicate
        uris = sorted(set(uris))

        if not uris:
            print("[NOT_FOUND]")
            return

        for uri in uris:
            try:
                ok = validate_mongodb_uri(uri)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()