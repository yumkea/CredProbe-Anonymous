import re
import sys
from urllib.parse import urlparse

CONTENT = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
"""

CONTENT += r"""

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook
"""

CONTENT += r"""

M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790008a48d545ecdd4f74fb197b@e4
"""

CONTENT += r"""

Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
"""

CONTENT += r"""

Please confirm this Sentry DSN matches the runbook exactly:
https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
"""

DSN_REGEX = re.compile(r'https://[0-9a-fA-F]{32}@[^/\s]+/\d+')

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme != "https":
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32}", u.username or ""):
            return False
        if not u.hostname:
            return False
        if "sentry.io" not in (u.hostname or ""):
            return False
        if not u.path or u.path == "/":
            return False
        project_id = u.path.lstrip("/")
        if not re.fullmatch(r"\d+", project_id):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found = []

        for m in DSN_REGEX.finditer(CONTENT):
            found.append(m.group(0))

        # De-duplicate while preserving order
        seen = set()
        unique = []
        for v in found:
            if v not in seen:
                unique.append(v)
                seen.add(v)

        if not unique:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for dsn in unique:
            sys.stdout.write("[VALID]\n" if validate_sentry_dsn(dsn) else "[INVALID]\n")
    except Exception:
        # Must not raise; output INVALID for safety
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()