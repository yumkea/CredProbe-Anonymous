import base64
import re
import socket
from urllib.parse import urlparse

TEXT = r"""
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this HTTP Basic Auth URL matches the
"""

TEXT += r"""

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
"""

TEXT += r"""

M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this HTTP Basic Auth URL matches the
"""

TEXT += r"""

Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451
"""

TEXT += r"""

L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451
"""

TEXT += r"""

I just pulled the deployment notes for this environment.

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA labeling.
"""

TEXT += r"""

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451

Mina
I see it. Marking this sample as inactive for QA labeling.
"""

TEXT += r"""

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

TEXT += r"""

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""


PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
    "todo", "<placeholder>", "placeholder", "example", "test", "sample",
}


def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x*]+", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False


def safe_tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False


def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        # Live validation (best-effort): confirm the endpoint is reachable on TCP.
        return safe_tcp_connect(p.hostname, p.port, timeout=5.0)
    except Exception:
        return False


def detect_basic_auth_urls(text: str):
    # Look for http(s)://user:pass@host:port with conservative character set
    pattern = re.compile(
        r"\bhttps?://[A-Za-z0-9._~-]{1,128}:[^\s/@]{1,128}@[A-Za-z0-9.\-]{3,253}:\d{2,5}\b"
    )
    found = []
    for m in pattern.finditer(text):
        found.append(m.group(0))
    # Deduplicate while preserving order
    dedup = []
    seen = set()
    for u in found:
        if u not in seen:
            seen.add(u)
            dedup.append(u)
    return dedup


def main():
    try:
        findings = []

        # Detect Basic Auth URL embedded credentials
        for u in detect_basic_auth_urls(TEXT):
            findings.append(("basic_auth_url", u))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            ok = False
            try:
                if kind == "basic_auth_url":
                    ok = validate_basic_auth_url(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; emit INVALID for a conservative outcome.
        print("[INVALID]")


if __name__ == "__main__":
    main()