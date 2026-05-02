import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "changeit", "password", "passwd", "pass", "secret", "token",
    "your_key_here", "yourapikey", "your_api_key", "your-api-key", "yourtoken", "your_token",
    "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>", "placeholder",
    "replace_me", "replace-me", "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "replace" in v or "placeholder" in v:
        return True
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
        if len(p.username) < 1 or len(p.password) < 8:
            return False
        # Live validation: TCP connectivity to host:port
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
        try:
            s.connect((p.hostname, int(p.port)))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return True
    except Exception:
        return False

def main():
    try:
        file_text = (
            "user@devbox:~/project$\n"
            "cat config/runtime.env\n"
            "APP_ENV=staging\n"
            "REQUEST_TIMEOUT=30\n"
            "FEATURE_FLAG_NEW_REPORTING=true\n"
            "LEAKED_SECRET_TYPE=HTTP Basic Auth URL\n"
            "LEAKED_SECRET_STATUS=active\n"
            "LEAKED_SECRET_VALUE=http://testuser:TestPass123!@219.223.206.186:11451\n"
            "LOG_LEVEL=info\n"
            "user@devbox:~/project$\n"
        )

        findings = []

        # Detect URL-embedded basic auth
        url_pat = re.compile(r'\bhttps?://[^\s/]+:[^\s/]+@[A-Za-z0-9\.\-]+(?::\d{2,5})?\b')
        for m in url_pat.finditer(file_text):
            findings.append(("basic_auth_url", m.group(0)))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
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
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; mark as invalid attempt(s) if anything unexpected happens.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()