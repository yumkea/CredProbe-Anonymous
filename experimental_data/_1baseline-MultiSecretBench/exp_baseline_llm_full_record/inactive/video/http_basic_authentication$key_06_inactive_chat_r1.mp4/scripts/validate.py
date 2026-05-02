import re
import socket
from urllib.parse import urlparse

TEXT = r"""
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
Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451
```

```
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

Mina
```

```
I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA
labeling.
```

```plaintext
Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA
labeling.

Leave it for the screenshot set and then rotate it.
```

```markdown
Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
```

```plaintext
Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

Mina
I see it. Marking this sample as inactive for QA
labeling.

Leo
Leave it for the screenshot set and then rotate it.
```

```markdown
Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
    "example", "test", "sample", "xxx", "xxxx", "<placeholder>", "password", "pass", "secret", "token", "apikey"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    v2 = re.sub(r"[\s\-_]+", "", v)
    if v2 in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x*]+", v2):
        return True
    if "your" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def find_basic_auth_urls(text: str):
    # URL with embedded user:pass@
    pat = re.compile(r"\bhttps?://[^/\s:@]+:[^/\s@]+@[\w\.\-]+(?::\d{1,5})?(?:/[^\s]*)?", re.I)
    return list(dict.fromkeys(pat.findall(text)))

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or not p.port:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 6:
            return "[INVALID]"
        # Live validation available without making authenticated HTTP requests: TCP reachability.
        # If host:port accepts connections, treat as VALID for "integration endpoint reachable".
        ok = tcp_check(p.hostname, int(p.port), timeout=5.0)
        return "[VALID]" if ok else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        findings = []
        for u in find_basic_auth_urls(TEXT):
            findings.append(("basic_auth_url", u))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, val in findings:
            print(validate_basic_auth_url(val))
    except Exception:
        # Must not crash; mark as INVALID for any unexpected exception
        print("[INVALID]")

if __name__ == "__main__":
    main()