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
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        user = p.username
        pwd = p.password
        if not host:
            return False
        if user is None or pwd is None:
            return False
        # basic sanity (avoid placeholders)
        if len(user) < 1 or len(pwd) < 1:
            return False
        low = pwd.strip().lower()
        if low in {"changeme", "change_me", "password", "passw0rd", "yourpassword", "your_password", "your_pass", "xxx", "test"}:
            return False

        # Live validation via TCP reachability (Mongo auth requires pymongo; but TCP check is live and safe)
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    text = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String
```

```
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MongoDB Connection String
```

```
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
```

```plaintext
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
```

```plaintext
I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as active for QA labeling.
```

```plaintext
I just passed the deployment notes for this environment.

Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:Test Pass123!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as active for QA labeling.
```

```plaintext
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
"""
    # Extract MongoDB URIs; disallow spaces inside URI to reduce false positives
    candidates = set(re.findall(r'\bmongodb(?:\+srv)?://[^\s<>"`]+', text))
    # Also capture URI up to whitespace even if embedded in punctuation; strip trailing punctuation
    cleaned = set()
    for c in candidates:
        cleaned.add(c.rstrip(').,;]}>\'"'))
    candidates = [c for c in cleaned if c]

    if not candidates:
        print("[NOT_FOUND]")
        return

    # Validate each unique candidate
    for uri in sorted(candidates):
        try:
            if validate_mongodb_uri(uri):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, mark as invalid rather than raising
        print("[INVALID]")