import re
import sys
from urllib.parse import urlparse

FILE_TEXT = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4
"""

FILE_TEXT += r"""

M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4
"""

FILE_TEXT += r"""

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
"""

FILE_TEXT += r"""

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
"""

FILE_TEXT += r"""

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.
"""

FILE_TEXT += r"""

I am updating the rollout checklist now.

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4 5107367512320.inges.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.
"""

FILE_TEXT += r"""

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4 5107367512320.inges.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

FILE_TEXT += r"""

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o4 5107367512320.ings.us.sentry.io/451073658931455

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

FILE_TEXT += r"""

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.ings.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

FILE_TEXT += r"""

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecd74fb1b@o4 5107367512320.ings.us.sentry.io/451073658931455

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

FILE_TEXT += r"""

Posting the Sentry DSN here so we can verify the integration: https://2f0d5790009a48d545ecd74fb1b@o45107367512320.ings.us.sentry.io/451073658931455

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""


def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        dsn = dsn.strip()
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        # Sentry DSN key is typically 32 hex chars; allow 20-64 hex as lenient
        if not re.fullmatch(r"[0-9a-fA-F]{20,64}", u.username or ""):
            return False
        host = u.hostname or ""
        if not host:
            return False
        # Expected patterns like o123.ingest.sentry.io or o123.ingest.us.sentry.io; accept sentry.io anywhere
        if "sentry.io" not in host:
            return False
        # host should start with o<digits>
        if not re.match(r"^o\d+\.", host):
            return False
        # path should be /<project_id>
        proj = (u.path or "").lstrip("/")
        if not re.fullmatch(r"\d{3,}", proj):
            return False
        return True
    except Exception:
        return False


def extract_sentry_dsns(text: str):
    # Strict DSN extractor: no whitespace inside URL
    pat = re.compile(r"https?://[0-9a-fA-F]{20,64}@o\d+[A-Za-z0-9.\-]*sentry\.io/\d+")
    return sorted(set(pat.findall(text)))


def main():
    try:
        found_any = False
        dsns = extract_sentry_dsns(FILE_TEXT)
        for dsn in dsns:
            found_any = True
            try:
                print("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")
            except Exception:
                print("[INVALID]")
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; treat as invalid detection overall
        try:
            print("[INVALID]")
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())