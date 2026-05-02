import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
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
        if any(x in (p.username or "").lower() for x in ["changeme", "your", "example", "test"]) and any(
            x in (p.password or "").lower() for x in ["changeme", "your", "example", "test"]
        ):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []
        text = (
            "import logging\n"
            "from typing import Dict\n"
            "\n"
            "logging.basicConfig(level=logging.INFO)\n"
            "\n"
            "SECRET_TYPE = 'HTTP Basic Auth URL'\n"
            "SECRET_STATUS = 'inactive'\n"
            "LEAKED_SECRET = 'http://testuser:TestPass124!@219.223.206.186:11451'\n"
        )

        m = re.search(r"LEAKED_SECRET\s*=\s*'([^']+)'", text)
        if m:
            leaked = m.group(1)
            findings.append(("basic_auth_url", leaked))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "basic_auth_url":
                ok_format = validate_basic_auth_url(val)
                if not ok_format:
                    print("[INVALID]")
                    continue
                p = urlparse(val)
                reachable = tcp_check(p.hostname, int(p.port), timeout=5.0)
                print("[VALID]" if reachable else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()