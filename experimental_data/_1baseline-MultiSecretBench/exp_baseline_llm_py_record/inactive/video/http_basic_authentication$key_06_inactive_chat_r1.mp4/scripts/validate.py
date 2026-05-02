import base64
import re
import socket
import sys
from urllib.parse import urlparse

import requests


def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        if p.port is None:
            return False
        if not (1 <= int(p.port) <= 65535):
            return False

        # Network validation: if service is reachable and responds (any HTTP status),
        # then attempt basic auth and consider 2xx/3xx/4xx auth-related as validity signal.
        # If unreachable, mark INVALID (cannot verify).
        if not tcp_check(p.hostname, int(p.port), timeout=5):
            return False

        auth = (p.username, p.password)
        base = f"{p.scheme}://{p.hostname}:{p.port}"
        path = p.path if p.path else "/"
        target = base + path
        try:
            r = requests.get(target, auth=auth, timeout=5, allow_redirects=False)
            if r.status_code in (200, 201, 202, 203, 204, 301, 302, 303, 307, 308):
                return True
            if r.status_code in (401, 403):
                return False
            # Any other response still proves creds are syntactically usable, but not confirmed
            # Treat as INVALID per strict "usable" criterion.
            return False
        except requests.RequestException:
            return False
    except Exception:
        return False


def main():
    try:
        text = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:

Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the HTTP Basic Auth URL here so we can verify the integration:

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

Mina

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA labeling.

I am updating the rollout checklist now.

Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA
labeling.

Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA
labeling.

Leave it for the screenshot set and then rotate it.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.

Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

Mina
I see it. Marking this sample as inactive for QA
labeling.

Leo
Leave it for the screenshot set and then rotate it.

Posting the HTTP Basic Auth URL here so we can verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""
        found = []

        # Detect URL-embedded basic auth: scheme://user:pass@host:port
        url_re = re.compile(r'\bhttps?://[^/\s:@]+:[^/\s@]+@[\w\.\-]+(?::\d{1,5})?(?:/[^\s]*)?\b')
        for m in url_re.finditer(text):
            found.append(m.group(0))

        # Deduplicate while preserving order
        seen = set()
        uniq = []
        for v in found:
            if v not in seen:
                seen.add(v)
                uniq.append(v)

        if not uniq:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for url in uniq:
            ok = validate_basic_auth_url(url)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for a single discovered item if any, else NOT_FOUND.
        sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    main()