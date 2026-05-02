import re
import socket
from urllib.parse import urlparse

CONTENT = r"""
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this HTTP Basic Auth URL matches the
"""

CONTENT += r"""

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
"""

CONTENT += r"""

M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this HTTP Basic Auth URL matches the
"""

CONTENT += r"""

Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451
"""

CONTENT += r"""

L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451
"""

CONTENT += r"""

I just pulled the deployment notes for this environment.

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA labeling.
"""

CONTENT += r"""

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451

Mina
I see it. Marking this sample as inactive for QA labeling.
"""

CONTENT += r"""

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

CONTENT += r"""

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""


def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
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
        if len(p.username.strip()) == 0 or len(p.password.strip()) == 0:
            return False
        # Live-ish validation per constraints: TCP connectivity check to host:port
        return tcp_reachable(p.hostname, p.port, timeout=5.0)
    except Exception:
        return False


def find_basic_auth_urls(text: str):
    # Match http(s)://user:pass@host:port (pass may include common special chars, exclude whitespace/@)
    pat = re.compile(r'\bhttps?://[^\s/@:]+:[^\s/@]+@[A-Za-z0-9\.\-]+:\d{2,5}\b')
    return list(dict.fromkeys(pat.findall(text)))


def main():
    try:
        findings = []

        for url in find_basic_auth_urls(CONTENT):
            findings.append(("basic_auth_url", url))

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
        # Must not crash; if something goes wrong, be conservative and still exit 0.
        print("[INVALID]")


if __name__ == "__main__":
    main()