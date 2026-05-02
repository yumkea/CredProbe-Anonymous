import re
import socket
from urllib.parse import urlparse

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username or not p.password or not p.hostname:
            return False
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            s.close()
            return True
        except Exception:
            s.close()
            return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        text = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:

Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the HTTP Basic Auth URL here so we can verify the integration:

Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451
"""
        pattern = re.compile(r'https?://[^/\s:@]+:[^@\s/]+@[^\s/]+')
        matches = pattern.findall(text)
        seen = set()
        results = []
        for m in matches:
            if m in seen:
                continue
            seen.add(m)
            if validate_basic_auth_url(m):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")