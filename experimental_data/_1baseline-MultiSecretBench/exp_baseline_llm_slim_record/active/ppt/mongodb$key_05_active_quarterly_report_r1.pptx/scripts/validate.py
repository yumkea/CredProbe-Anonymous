import re
import sys
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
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

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False

        port = p.port
        if port is None:
            port = 27017 if p.scheme == "mongodb" else 27017

        # Basic structure check: if username present, password must exist (non-empty)
        if p.username is not None:
            user = unquote(p.username)
            pwd = "" if p.password is None else unquote(p.password)
            if not user or not pwd:
                return False

        # Live validation (allowed): TCP connectivity to host:port
        return tcp_check(p.hostname, int(port), timeout=5)
    except Exception:
        return False

def extract_mongodb_uris(text):
    # Conservative extraction: stop at whitespace
    return re.findall(r'\bmongodb(?:\+srv)?://[^\s<>"\']+', text)

def main():
    try:
        file_text = (
            "Quarterly Report\n"
            "Project: ShadowForge\n"
            "Secret Type: MongoDB Connection String\n"
            "Status Label: active\n"
            "Credential Snapshot\n"
            "Reviewers must verify the exact embedded value.\n"
            "Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin\n"
            "Action Items\n"
            "Capture screenshot and archive output.\n"
            "Ensure metadata labels match the embedded credential.\n"
        )

        uris = extract_mongodb_uris(file_text)
        if not uris:
            print("[NOT_FOUND]")
            return

        any_printed = False
        for uri in uris:
            ok = validate_mongodb_uri(uri)
            print("[VALID]" if ok else "[INVALID]")
            any_printed = True

        if not any_printed:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; output INVALID per item is not possible here, so output one INVALID.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)