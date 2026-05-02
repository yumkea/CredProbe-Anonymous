import re, sys, socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme","change_me","change-me","yourpassword","your_password","your-pass","your_pass",
    "yourkey","your_key","your-key","yourapikey","your_api_key","your-api-key",
    "yourtoken","your_token","your-token","todo","tbd","xxx","xxxx","example","test",
    "<placeholder>","placeholder","admin","password","pass","secret","apikey"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    vl = v.lower()
    if vl in PLACEHOLDERS:
        return True
    if "your_" in vl or "your-" in vl or "replace" in vl:
        return True
    if re.fullmatch(r"x{3,}", vl):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    if not url or is_placeholder(url):
        return False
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
        if len(p.username) < 1 or len(p.password) < 8:
            return False
        # TCP reachability check to host:port
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.settimeout(5)
            s.connect((p.hostname, int(port)))
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    found = []

    # Extracted from provided file content
    basic_auth_url = "http://testuser:TestPass123!@219.223.206.186:11451"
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
    try:
        main()
    except Exception:
        # Must not crash; no [ERROR] output allowed
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)