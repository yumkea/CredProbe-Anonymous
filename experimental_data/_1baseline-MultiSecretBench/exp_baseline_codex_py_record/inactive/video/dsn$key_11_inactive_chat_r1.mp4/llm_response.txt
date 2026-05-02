import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if "sentry.io" not in p.hostname:
            return False
        path = (p.path or "").strip("/")
        if not path.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4

M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4 5107367512320.inges.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4 5107367512320.inges.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4 5107367512320.ings.us.sentry.io/451073658931455

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.ings.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecd74fb1b@o4 5107367512320.ings.us.sentry.io/451073658931455

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecd74fb1b@o45107367512320.ings.us.sentry.io/451073658931455

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
        dsn_pattern = re.compile(r'https?://[^\s]+')
        candidates = dsn_pattern.findall(content)
        # Keep only likely sentry DSNs
        dsns = []
        seen = set()
        for c in candidates:
            if "@o" in c and "sentry.io" in c and c not in seen:
                seen.add(c)
                dsns.append(c)

        if not dsns:
            print("[NOT_FOUND]")
            return

        for dsn in dsns:
            if is_valid_sentry_dsn(dsn):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()