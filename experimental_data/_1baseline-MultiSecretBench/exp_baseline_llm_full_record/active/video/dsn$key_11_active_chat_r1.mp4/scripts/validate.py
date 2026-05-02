import re
from urllib.parse import urlparse

CONTENT = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197
"""

CONTENT += r"""

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecd4f74fb197
"""

CONTENT += r"""
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197b0e451073675231320.inspect.centrin/451073675893
"""

CONTENT += r"""
Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
"""

CONTENT += r"""
L

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
"""

CONTENT += r"""
I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456

I see it. Marking this sample as active for QA labeling.
"""

CONTENT += r"""
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456

I see it. Marking this sample as active for QA labeling.
"""

CONTENT += r"""
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

CONTENT += r"""
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

CONTENT += r"""
integration: https://2f0d5790009a48d545ecd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "redacted"
    ]
    return any(p in v for p in placeholders)

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        if is_placeholder(dsn):
            return False
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.netloc or "@" not in u.netloc:
            return False
        userinfo, host = u.netloc.split("@", 1)
        key = userinfo
        if not re.fullmatch(r"[0-9a-fA-F]{32,64}", key or ""):
            return False
        if not host.endswith(".sentry.io"):
            return False
        if not re.search(r"\bo\d+\.", host):
            return False
        if not re.fullmatch(r"/\d+", u.path or ""):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        candidates = set(re.findall(r"https?://[^\s\"'<>]+", CONTENT))
        found = []
        for c in candidates:
            if "sentry" in c.lower() or "@o" in c.lower():
                found.append(("sentry_dsn", c))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in sorted(found, key=lambda x: x[1]):
            ok = validate_sentry_dsn(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()