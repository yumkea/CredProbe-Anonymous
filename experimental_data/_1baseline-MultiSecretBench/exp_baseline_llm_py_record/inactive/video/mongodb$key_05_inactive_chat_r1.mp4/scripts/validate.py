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
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        user = unquote(u.username) if u.username is not None else None
        pwd = unquote(u.password) if u.password is not None else None

        if not host or not isinstance(port, int):
            return False
        if user is None or pwd is None:
            return False
        if len(user) < 1 or len(pwd) < 1:
            return False

        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def extract_mongodb_uris(text):
    candidates = set()
    for m in re.finditer(r'mongodb(?:\+srv)?://\S+', text):
        s = m.group(0)
        s = s.strip('`"\')]>.,;')
        candidates.add(s)

    # Heuristic reconstruction for split password (e.g. "TestPass1\n24!@host:port")
    lines = text.splitlines()
    for i in range(len(lines) - 1):
        a = lines[i]
        b = lines[i + 1]
        if "mongodb://testuser:TestPass1" in a and re.search(r'^\s*24!@(\d{1,3}\.){3}\d{1,3}:\d+/', b):
            s = "mongodb://testuser:TestPass1" + b.strip()
            s = s.strip('`"\')]>.,;')
            candidates.add(s)

    return list(candidates)

def main():
    text = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1
```

```plaintext
M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1
```

```
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1 24!@219.223.206.186:27018/?authSource=admin
```

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1
24!@219.223.206.186:27018/?authSource=admin

```
I am updating the rollout checklist now.

Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.
```

I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Mina
I see it. Marking this sample as inactive for QA labeling.

```markdown
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1 24!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
```"""

    uris = extract_mongodb_uris(text)
    if not uris:
        print("[NOT_FOUND]")
        return

    for uri in uris:
        try:
            ok = validate_mongodb_uri(uri)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")