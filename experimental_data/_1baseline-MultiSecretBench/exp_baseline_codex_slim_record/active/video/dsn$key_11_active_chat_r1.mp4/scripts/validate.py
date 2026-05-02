import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        public_key, host = p.netloc.split("@", 1)
        if not re.fullmatch(r"[a-fA-F0-9]{32}", public_key):
            return False
        if not host:
            return False
        if not p.path or p.path == "/":
            return False
        project_id = p.path.strip("/").split("/")[-1]
        if not re.fullmatch(r"\d{3,20}", project_id):
            return False
        return True
    except Exception:
        return False

def main():
    try:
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
        url_pattern = re.compile(r"https?://[^\s)>\]\"']+")
        candidates = set(url_pattern.findall(text))
        found_any = False
        for c in sorted(candidates):
            if "sentry.io" in c or "@o" in c:
                found_any = True
                print("[VALID]" if is_valid_sentry_dsn(c) else "[INVALID]")
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()