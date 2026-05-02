import re
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "secret"
    }
    return v in placeholders

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username or not p.password or not p.hostname:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False

        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = r'''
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
'''
        urls = re.findall(r'https?://[^\s\'"<>]+', content)
        findings = []
        seen = set()
        for u in urls:
            parsed = urlparse(u)
            if parsed.username and parsed.password and parsed.hostname:
                if u not in seen:
                    seen.add(u)
                    findings.append(u)

        if not findings:
            print("[NOT_FOUND]")
            return

        for u in findings:
            if validate_basic_auth_url(u):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()