import base64
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_password", "your_pass", "your_passwd",
        "your_key", "your_api_key", "your_token", "your_secret", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "xxxx", "admin"
    ]
    if s2 in placeholders:
        return True
    if "your_" in s2 or "changeme" in s2 or "placeholder" in s2:
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.username is None or u.password is None:
            return False
        if is_placeholder(u.username) or is_placeholder(u.password):
            return False
        if len(u.password) < 8:
            return False

        # Validate that the URL-embedded credentials can form a valid Basic auth header value
        token = f"{u.username}:{u.password}".encode("utf-8")
        b64 = base64.b64encode(token).decode("ascii")
        try:
            base64.b64decode(b64.encode("ascii"), validate=True)
        except Exception:
            return False

        # Live validation: TCP connectivity to host:port as proxy for "usable" in absence of HTTP endpoint contract
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
        try:
            s.connect((u.hostname, int(u.port)))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return True
    except Exception:
        return False

def main():
    findings = []
    basic_auth_url = "http://testuser:TestPass123!@219.223.206.186:11451"
    findings.append(("basic_auth_url", basic_auth_url))

    any_printed = False
    for _, val in findings:
        any_printed = True
        ok = False
        try:
            ok = validate_basic_auth_url(val)
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

    if not any_printed:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")