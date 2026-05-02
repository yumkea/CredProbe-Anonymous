import re
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "pass", "token"
    }
    return v in placeholders or v.startswith("your_") or v.endswith("_here")

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.username or not p.password or not p.hostname:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 8:
            return "[INVALID]"
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            s.close()
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = r"""
Mina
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

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

Mina

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA labeling.
"""
        urls = re.findall(r'https?://[^\s\'"<>]+', text)
        basic_auth_urls = []
        seen = set()
        for u in urls:
            pu = urlparse(u)
            if pu.username and pu.password and pu.hostname:
                key = (pu.scheme, pu.username, pu.password, pu.hostname, pu.port)
                if key not in seen:
                    seen.add(key)
                    basic_auth_urls.append(u)

        if not basic_auth_urls:
            print("[NOT_FOUND]")
            return

        for u in basic_auth_urls:
            print(validate_basic_auth_url(u))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()