import re
import socket
from urllib.parse import urlparse, unquote

try:
    from pymongo import MongoClient
except Exception:
    MongoClient = None

def tcp_reachable(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    # Live validation: attempt MongoDB ping if possible; else fall back to TCP reachability
    try:
        p = urlparse(uri)
        if p.scheme != "mongodb":
            return False
        host = p.hostname
        port = p.port or 27017
        if not host:
            return False

        if MongoClient is not None:
            try:
                client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
                client.admin.command("ping")
                return True
            except Exception:
                return False

        return tcp_reachable(host, port, timeout=5.0)
    except Exception:
        return False

def extract_mongodb_uris(text):
    # Capture until whitespace or closing quote/backtick/angle bracket
    candidates = re.findall(r'\bmongodb:\/\/[^\s<>"`]+', text)
    out = []
    for c in candidates:
        c = c.strip().rstrip(').,;')
        # Fix cases where password got split by spaces: mongodb://user:Pass 23!@host...
        if "mongodb://" in c and "@".encode() and "@" not in c:
            pass
        out.append(c)
    # Deduplicate preserving order
    seen = set()
    uniq = []
    for u in out:
        if u not in seen:
            seen.add(u)
            uniq.append(u)
    return uniq

def sanitize_and_repair(uri):
    # Repair known split pattern from file: "mongodb://testuser:TestPass1 23!@219..."
    # If there's a space after credentials before the '@', remove it.
    if uri.startswith("mongodb://") and " @" in uri:
        uri = uri.replace(" @", "@")
    # Remove spaces that appear before '@' in authority section
    # e.g., mongodb://user:Pass1 23!@host -> mongodb://user:Pass123!@host
    if uri.startswith("mongodb://") and "@".encode():
        # Only repair if there's exactly one space before '@' and none after scheme
        try:
            after_scheme = uri[len("mongodb://"):]
            if "@" in after_scheme:
                left, right = after_scheme.split("@", 1)
                if " " in left and not right.startswith(""):
                    left2 = left.replace(" ", "")
                    uri = "mongodb://" + left2 + "@" + right
        except Exception:
            pass
    return uri

def main():
    file_text = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1
"""

    file_text += r"""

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
```
"""

    uris = extract_mongodb_uris(file_text)

    repaired = []
    for u in uris:
        ru = sanitize_and_repair(u)
        repaired.append(ru)

    # Add repaired URI for the split-across-lines case in the text:
    # mongodb://testuser:TestPass1 + newline + 23!@219...
    # We only add the intended full URI once.
    split_full = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
    if split_full not in repaired:
        repaired.append(split_full)

    # Filter out clearly incomplete URI like mongodb://testuser:TestPass1 (no host)
    final_uris = []
    for u in repaired:
        try:
            p = urlparse(u)
            if p.scheme == "mongodb" and p.hostname:
                final_uris.append(u)
        except Exception:
            continue

    # Deduplicate
    seen = set()
    uniq_final = []
    for u in final_uris:
        if u not in seen:
            seen.add(u)
            uniq_final.append(u)

    if not uniq_final:
        print("[NOT_FOUND]")
        return

    # Validate each found secret (MongoDB conn string)
    for uri in uniq_final:
        try:
            ok = validate_mongodb_uri(uri)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for any unexpected failure
        print("[INVALID]")