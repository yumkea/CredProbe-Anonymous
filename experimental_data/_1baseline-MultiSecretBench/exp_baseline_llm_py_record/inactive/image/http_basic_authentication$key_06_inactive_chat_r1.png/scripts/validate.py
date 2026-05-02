import re
import sys
import base64
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your_token_here",
    "todo", "tbd", "example", "test", "dummy", "placeholder", "<placeholder>", "xxx", "xxxx"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if any(p in v for p in ["<your", "your_", "your-", "replace_me", "replace-me"]):
        return True
    return False

def safe_b64decode(s: str) -> bool:
    try:
        pad = (-len(s)) % 4
        s2 = s + ("=" * pad)
        base64.b64decode(s2.encode("ascii"), validate=True)
        return True
    except Exception:
        return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 4:
            return False

        host = p.hostname
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80

        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    try:
        findings = []

        file_text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the HTTP Basic Auth URL here so we can
verify the integration:
http://testuser:TestPass124!@219.223.206.186:11451
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

        # Extract URL-embedded basic auth (user:pass@host)
        url_pat = re.compile(r'\bhttps?://[^\s/]+@[^\s]+', re.IGNORECASE)
        urls = url_pat.findall(file_text)

        # Also handle cases without path by extending to end of line
        if not urls:
            url_pat2 = re.compile(r'\bhttps?://[^\s]+', re.IGNORECASE)
            urls = url_pat2.findall(file_text)

        basic_auth_urls = []
        for u in urls:
            try:
                p = urlparse(u)
                if p.username is not None and p.password is not None and p.hostname:
                    basic_auth_urls.append(u)
            except Exception:
                continue

        for u in basic_auth_urls:
            ok = validate_basic_auth_url(u, timeout=5.0)
            findings.append("[VALID]" if ok else "[INVALID]")

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(findings) + "\n")

    except Exception:
        # Must not crash; output INVALID if anything unexpected happens
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()