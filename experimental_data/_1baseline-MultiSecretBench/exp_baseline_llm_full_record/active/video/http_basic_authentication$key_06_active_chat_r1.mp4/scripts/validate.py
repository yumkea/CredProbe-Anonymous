import re
import socket
from urllib.parse import urlparse

FILE_TEXT = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
```

```plaintext
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the HTTP Basic Auth URL here so we can verify the integration:
```

```
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451
```

```
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451
```

```
I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451

I see it. Marking this sample as active for QA labeling.
```

I am updating the rollout checklist now.
Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451
Mina
I see it. Marking this sample as active for QA labeling.
Leo

```plaintext
Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451

I see it. Marking this sample as active for QA
labeling.

Leave it for the screenshot set and then rotate it.
```

```markdown
Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
```

```plaintext
Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451

Mina
I see it. Marking this sample as active for QA
labeling.

Leo
Leave it for the screenshot set and then rotate it.
```

```markdown
Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass123!@219.223.206.186:11451

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
    "todo", "tbd", "example", "sample", "xxx", "xxxx", "<placeholder>", "placeholder",
    "test", "password", "pass", "admin"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x*._-]{3,}", v or ""):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def find_basic_auth_urls(text: str):
    urls = set()
    for m in re.finditer(r"\bhttps?://[^\s<>()\"']+", text):
        u = m.group(0).rstrip(".,;)]}")
        try:
            p = urlparse(u)
        except Exception:
            continue
        if p.scheme in ("http", "https") and p.username is not None and p.password is not None and p.hostname:
            urls.add(u)
    return sorted(urls)

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.username is None or p.password is None or not p.hostname:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 6:
            return "[INVALID]"
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        ok = tcp_reachable(p.hostname, int(port), timeout=5.0)
        return "[VALID]" if ok else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        findings = []

        basic_urls = find_basic_auth_urls(FILE_TEXT)
        for u in basic_urls:
            findings.append(("basic_auth_url", u))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "basic_auth_url":
                print(validate_basic_auth_url(val))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()