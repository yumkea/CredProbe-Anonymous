import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url):
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname or u.port is None:
            return False
        if u.username is None or u.password is None:
            return False
        if len(u.username) < 1 or len(u.password) < 1:
            return False
        # Live validation: TCP reachability of host:port
        return tcp_check(u.hostname, u.port, timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    content = r"""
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

    # Detect URL-embedded basic auth
    urls = set(re.findall(r'\bhttps?://[^\s<>"\]]+', content))
    for url in urls:
        if "@" in url and "://" in url:
            # Ensure it parses as userinfo@
            try:
                u = urlparse(url)
                if u.username is not None and u.password is not None:
                    found.append(("basic_auth_url", url))
            except Exception:
                continue

    if not found:
        print("[NOT_FOUND]")
        return

    for _, value in found:
        try:
            ok = validate_basic_auth_url(value)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding set, but if nothing printed, print INVALID
        try:
            print("[INVALID]")
        except Exception:
            pass