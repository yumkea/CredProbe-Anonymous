import base64
import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        # Placeholder check (lenient but avoids obvious examples)
        placeholder = re.compile(r"^(x+|changeme|change_me|your_.*|todo|example|test)$", re.I)
        if placeholder.match(p.username.strip()) or placeholder.match(p.password.strip()):
            return False
        # Live validation: TCP reachability to host:port
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    basic_auth_url = "http://testuser:TestPass124!@219.223.206.186:11451"
    # Detect URL-embedded basic auth
    if re.search(r"^https?://[^/\s:@]+:[^/\s@]+@[^/\s:]+:\d+", basic_auth_url):
        found.append(("basic_auth_url", basic_auth_url))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, val in found:
        try:
            ok = validate_basic_auth_url(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()