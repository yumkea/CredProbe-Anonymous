import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if "sentry.io" not in p.hostname and "centrin" not in p.hostname:
            return False
        path = p.path.strip("/")
        if not path or not path.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    text = """
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecd4f74fb197
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197b0e451073675231320.inspect.centrin/451073675893
Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
L

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456

I see it. Marking this sample as active for QA labeling.
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456

I see it. Marking this sample as active for QA labeling.
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
integration: https://2f0d5790009a48d545ecd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
    try:
        url_pattern = r'https?://[^\s)>"\']+'
        urls = re.findall(url_pattern, text)
        dsn_candidates = []
        for u in urls:
            if "sentry" in u or "@o" in u:
                dsn_candidates.append(u.rstrip('.,;'))
        if not dsn_candidates:
            print("[NOT_FOUND]")
            return
        for dsn in dsn_candidates:
            if is_valid_sentry_dsn(dsn):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()