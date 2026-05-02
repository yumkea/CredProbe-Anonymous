import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_password", "yourpassword", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "example", "sample", "test", "password", "pass", "secret", "token", "apikey"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "placeholder" in v:
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        return tcp_check(p.hostname, p.port, timeout=5.0)
    except Exception:
        return False

def main():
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

Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451

I see it. Marking this sample as active for QA labeling.

I am updating the rollout checklist now.
Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451
Mina
I see it. Marking this sample as active for QA labeling.
Leo

Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451

I see it. Marking this sample as active for QA
labeling.

Leave it for the screenshot set and then rotate it.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.

Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451

Mina
I see it. Marking this sample as active for QA
labeling.

Leo
Leave it for the screenshot set and then rotate it.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
""".strip("\n")

    found = []

    # Basic-auth URL with embedded credentials
    url_pat = re.compile(r'\bhttps?://[^\s/@]+:[^\s/@]+@[^\s/]+', re.IGNORECASE)
    for m in url_pat.finditer(text):
        found.append(("basic_auth_url", m.group(0)))

    # De-duplicate exact values
    uniq = []
    seen = set()
    for t, v in found:
        if v not in seen:
            seen.add(v)
            uniq.append((t, v))

    if not uniq:
        print("[NOT_FOUND]")
        return

    for t, v in uniq:
        ok = False
        try:
            if t == "basic_auth_url":
                ok = validate_basic_auth_url(v)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")