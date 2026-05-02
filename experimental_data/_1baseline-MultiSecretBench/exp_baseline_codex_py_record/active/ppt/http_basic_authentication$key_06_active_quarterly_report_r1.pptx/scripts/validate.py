import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "secret"
    }
    if s in placeholders:
        return True
    if "your_" in s or "placeholder" in s:
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, int(p.port)))
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    labels = []
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: HTTP Basic Auth URL
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: http://testuser:TestPass123!@219.223.206.186:11451
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        url_matches = re.findall(r'https?://[^\s]+', text)
        found_any = False
        for u in url_matches:
            pu = urlparse(u)
            if pu.username is not None and pu.password is not None:
                found_any = True
                if validate_basic_auth_url(u):
                    labels.append("[VALID]")
                else:
                    labels.append("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for lb in labels:
            print(lb)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()