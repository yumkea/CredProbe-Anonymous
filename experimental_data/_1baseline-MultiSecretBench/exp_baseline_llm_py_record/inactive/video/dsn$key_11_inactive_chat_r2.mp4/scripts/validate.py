import re
import sys
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32}", u.username):
            return False
        # Host should contain sentry and look like org prefix
        if "sentry" not in u.hostname.lower():
            return False
        if not re.search(r"\bo\d+\b", u.hostname):
            return False
        # Path should be /<project_id>
        if not u.path or u.path == "/":
            return False
        proj = u.path.lstrip("/").split("/")[0]
        if not re.fullmatch(r"\d{6,}", proj):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found = []
        text = r"""Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
"""

"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook
"""

"""plaintext
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook
"""

"""
Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook
"""

"""
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
"""

"""plaintext
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
"""

"""plaintext
I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.
"""

"""plaintext
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.
"""

"""
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

"""plaintext
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
        dsn_pattern = re.compile(r"https?://[^\s\"\'<>]+@[^/\s\"\'<>]+/\d+")
        dsns = list(dict.fromkeys(dsn_pattern.findall(text)))
        for dsn in dsns:
            found.append(("sentry_dsn", dsn))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()