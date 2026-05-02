import re
import socket
from urllib.parse import urlparse

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if p.port is None:
            port = 443 if p.scheme == "https" else 80
        else:
            port = p.port
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """Mina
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
        urls = re.findall(r'https?://[^\s\'"<>]+', content)
        found = []
        for u in urls:
            if re.match(r'^https?://[^/@:\s]+:[^/@\s]+@[^/\s]+', u):
                if u not in found:
                    found.append(u)

        if not found:
            print("[NOT_FOUND]")
        else:
            for u in found:
                print("[VALID]" if validate_basic_auth_url(u) else "[INVALID]")
    except Exception:
        print("[INVALID]")