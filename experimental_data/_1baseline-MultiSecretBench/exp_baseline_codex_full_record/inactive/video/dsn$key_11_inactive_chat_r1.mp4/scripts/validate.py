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
        host = p.hostname.lower()
        if "sentry.io" not in host:
            return False
        path = (p.path or "").strip("/")
        if not path or not path.isdigit():
            return False
        if not re.fullmatch(r"[A-Fa-f0-9]{16,64}", p.username or ""):
            return False
        return True
    except Exception:
        return False

def main():
    labels = []
    try:
        content = """Mina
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
Leave it for the screenshot set and then rotate it."""
        dsn_candidates = set(re.findall(r'https?://[^\s`"\'<>]+', content))
        for dsn in sorted(dsn_candidates):
            if "sentry.io" in dsn.lower():
                labels.append("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")
        if not labels:
            print("[NOT_FOUND]")
        else:
            for l in labels:
                print(l)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()