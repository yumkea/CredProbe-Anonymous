import re
import sys
from urllib.parse import urlparse

LABEL_VALID = "[VALID]"
LABEL_INVALID = "[INVALID]"
LABEL_NOT_FOUND = "[NOT_FOUND]"

FILE_TEXT = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
```

```
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook
```

```plaintext
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook
```

```
M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790008a48d545ecdd4f74fb197b@e4
```

```
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
```

```plaintext
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
```

```plaintext
I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook exactly:
https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456

I see it. Marking this sample as active for QA labeling.
```

```plaintext
I just passed the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456

I see it. Marking this sample as active for QA labeling.
```

```plaintext
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
```

```plaintext
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```
"""

def is_hex(s):
    return bool(re.fullmatch(r"[0-9a-fA-F]+", s or ""))

def validate_sentry_dsn(dsn):
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not is_hex(u.username) or len(u.username) != 32:
            return False
        host = u.hostname or ""
        if not host:
            return False
        if not host.endswith("sentry.io"):
            return False
        path = (u.path or "").strip("/")
        if not path or not re.fullmatch(r"\d+", path):
            return False
        return True
    except Exception:
        return False

def find_sentry_dsns(text):
    # Capture https://<key>@<host>/<project> patterns (allow various subdomains)
    candidates = re.findall(r"https?://[^\s'\"<>]+", text)
    dsns = []
    for c in candidates:
        if "@"" in c:
            dsns.append(c.rstrip(").,;]}>\"'"))
    # Deduplicate while preserving order
    seen = set()
    out = []
    for d in dsns:
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out

def main():
    try:
        dsns = find_sentry_dsns(FILE_TEXT)
        if not dsns:
            sys.stdout.write(LABEL_NOT_FOUND + "\n")
            return

        printed = 0
        for dsn in dsns:
            # Validate only if it looks like a Sentry DSN-ish host; otherwise ignore to avoid false positives
            u = urlparse(dsn)
            host = (u.hostname or "")
            if not host or "sentry" not in host:
                continue
            ok = validate_sentry_dsn(dsn)
            sys.stdout.write((LABEL_VALID if ok else LABEL_INVALID) + "\n")
            printed += 1

        if printed == 0:
            sys.stdout.write(LABEL_NOT_FOUND + "\n")
    except Exception:
        # Must not raise; treat as invalid finding if something went wrong after detection
        sys.stdout.write(LABEL_INVALID + "\n")

if __name__ == "__main__":
    main()