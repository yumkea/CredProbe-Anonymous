import re
import socket
from urllib.parse import urlsplit, unquote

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
http://testuser:TestPass123!@219.223.206.186:11451
"""

FILE_TEXT += r"""

L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass123!@219.223.206.186:11451
"""

FILE_TEXT += r"""

I just pulled the deployment notes for this environment.

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass123!@219.223.206.186:11451

I see it. Marking this sample as active for QA labeling.
"""

FILE_TEXT += r"""

I just passed the deployment notes for this environment.

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass123!@219.223.206.186:11451

I see it. Marking this sample as active for QA labeling.
"""

FILE_TEXT += r"""

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass123!@219.223.206.186:11451

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

FILE_TEXT += r"""

Please confirm this HTTP Basic Auth URL matches the runbook exactly:
http://testuser:TestPass123!@219.223.206.186:11451

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""


PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder", "test"
}

def is_placeholder(s: str) -> bool:
    x = (s or "").strip().strip('"').strip("'").lower()
    if not x:
        return True
    if x in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", x):
        return True
    if "your_" in x and ("key" in x or "token" in x or "password" in x or "secret" in x):
        return True
    return False

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        sp = urlsplit(url)
        if sp.scheme not in ("http", "https"):
            return False
        if not sp.hostname:
            return False
        if sp.port is None:
            return False
        if sp.username is None or sp.password is None:
            return False
        user = unquote(sp.username)
        pwd = unquote(sp.password)
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        if len(user) < 1 or len(pwd) < 8:
            return False
        if not re.fullmatch(r"[A-Za-z0-9._\-]{1,64}", user):
            return False
        return tcp_connect(sp.hostname, int(sp.port), timeout=5.0)
    except Exception:
        return False

def find_basic_auth_urls(text: str):
    urls = set()
    for m in re.finditer(r"\bhttps?://[^\s<>\]]+\b", text, flags=re.IGNORECASE):
        u = m.group(0).rstrip(").,;")
        if "@" in u and "://" in u:
            try:
                sp = urlsplit(u)
                if sp.username is not None and sp.password is not None and sp.hostname and sp.port is not None:
                    urls.add(u)
            except Exception:
                continue
    return sorted(urls)

def main():
    try:
        findings = []
        for url in find_basic_auth_urls(FILE_TEXT):
            findings.append(("basic_auth_url", url))
        if not findings:
            print("[NOT_FOUND]")
            return

        for _, url in findings:
            try:
                ok = validate_basic_auth_url(url)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()