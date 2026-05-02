import re
import sys
from urllib.parse import urlparse, parse_qs

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000), socketTimeoutMS=int(timeout * 1000))
        client.admin.command("ping")
        return True
    except Exception:
        return False

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "xxx", "todo", "<placeholder>", "placeholder",
        "example", "sample", "test_key", "testtoken", "dummy", "replace_me"
    ]
    return any(p in v for p in placeholders)

def detect_mongodb_uri(text: str):
    # Prefer URIs in quotes, and require user:pass@
    pat = re.compile(r"""(?i)\b(mongodb(?:\+srv)?://[^\s'"<>]+)""")
    out = []
    for m in pat.finditer(text):
        uri = m.group(1)
        try:
            u = urlparse(uri)
            if u.scheme not in ("mongodb", "mongodb+srv"):
                continue
            if not (u.username and u.password and u.hostname):
                continue
            out.append(uri)
        except Exception:
            continue
    # de-dup preserve order
    seen = set()
    dedup = []
    for x in out:
        if x not in seen:
            seen.add(x)
            dedup.append(x)
    return dedup

def main():
    file_text = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'MongoDB Connection String'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin'


def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }


def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)


if __name__ == "__main__":
    main()
"""
    findings = []

    mongodb_uris = detect_mongodb_uri(file_text)
    for uri in mongodb_uris:
        # basic sanity checks
        try:
            u = urlparse(uri)
            if is_placeholder(u.password or "") or is_placeholder(u.username or ""):
                findings.append(False)
                continue
            port = u.port
            if port is None:
                port = 27017
            if not (1 <= int(port) <= 65535):
                findings.append(False)
                continue
            # If authSource exists and empty => invalid
            qs = parse_qs(u.query or "")
            if "authSource" in qs and any((v is None or str(v).strip() == "") for v in qs.get("authSource", [])):
                findings.append(False)
                continue
        except Exception:
            findings.append(False)
            continue

        ok = validate_mongodb_uri(uri, timeout=5.0)
        findings.append(bool(ok))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for ok in findings:
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid rather than raising.
        sys.stdout.write("[INVALID]\n")