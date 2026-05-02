import re
import socket
from urllib.parse import urlparse

FILE_TEXT = r"""
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this HTTP Basic Auth URL matches the
"""

FILE_TEXT += r"""

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
"""

FILE_TEXT += r"""

M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this HTTP Basic Auth URL matches the
"""

FILE_TEXT += r"""

Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451
"""

FILE_TEXT += r"""

L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451
"""

FILE_TEXT += r"""

I just pulled the deployment notes for this environment.

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA labeling.
"""

FILE_TEXT += r"""

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451

Mina
I see it. Marking this sample as inactive for QA labeling.
"""

FILE_TEXT += r"""

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

FILE_TEXT += r"""

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass124!@219.223.206.186:11451

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""


def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass


def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        # Live validation allowed: if service is reachable at host:port, treat as VALID.
        return tcp_check(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False


def main():
    try:
        found = []

        # URL-embedded Basic Auth (user:pass@host)
        for m in re.finditer(r'\bhttps?://[^\s/]+:[^\s/]+@[^\s/]+', FILE_TEXT):
            found.append(m.group(0))

        if not found:
            print("[NOT_FOUND]")
            return

        for item in found:
            try:
                ok = validate_basic_auth_url(item)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must never crash; no [ERROR] output
        try:
            print("[INVALID]")
        except Exception:
            pass


if __name__ == "__main__":
    main()