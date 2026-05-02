import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        dsn = dsn.strip()
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc or "@" not in u.netloc:
            return False

        auth, host = u.netloc.split("@", 1)
        if not auth:
            return False

        # public key (Sentry DSN key) is typically 32 hex chars; accept 20-64 hex to be lenient
        if not re.fullmatch(r"[0-9a-fA-F]{20,64}", auth):
            return False

        # host should look like o<digits>.<region>.sentry.io (or custom); at least contain a dot
        if "." not in host:
            return False

        # path should be /<project_id> (digits)
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{3,20}", path):
            return False

        return True
    except Exception:
        return False

def extract_dsns(text: str):
    # capture URL until whitespace or closing punctuation
    pattern = re.compile(r"https?://[^\s<>()\"\']+")
    candidates = pattern.findall(text)
    dsns = []
    for c in candidates:
        if "@o" in c and "sentry.io" in c:
            dsns.append(c)
    # de-dup preserving order
    seen = set()
    out = []
    for d in dsns:
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out

FILE_TEXT = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4

```
M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4
```

```
Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
```

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

```
I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.
```

```markdown
I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4 5107367512320.inges.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4 5107367512320.inges.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
```

```plaintext
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4 5107367512320.ings.us.sentry.io/451073658931455

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```

```markdown
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.ings.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
```

```
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecd74fb1b@o4 5107367512320.ings.us.sentry.io/451073658931455

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```

```
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecd74fb1b@o45107367512320.ings.us.sentry.io/451073658931455

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```
"""

def main():
    try:
        dsns = extract_dsns(FILE_TEXT)
        if not dsns:
            print("[NOT_FOUND]")
            return

        for dsn in dsns:
            if validate_sentry_dsn(dsn):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        # must not crash; mark as invalid for the single attempted finding
        print("[INVALID]")

if __name__ == "__main__":
    main()