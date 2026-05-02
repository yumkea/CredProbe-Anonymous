import re
import socket
from urllib.parse import urlparse

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username or not p.password or not p.hostname:
            return False
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

def main():
    try:
        content = """Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this HTTP Basic Auth URL matches the
http://testuser:TestPass123!@219.223.206.186:11451
"""
        pattern = re.compile(r'https?://[^/\s:@]+:[^@\s]+@[^/\s:]+(?::\d+)?')
        matches = pattern.findall(content)

        if not matches:
            print("[NOT_FOUND]")
            return

        for m in matches:
            if validate_basic_auth_url(m):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()