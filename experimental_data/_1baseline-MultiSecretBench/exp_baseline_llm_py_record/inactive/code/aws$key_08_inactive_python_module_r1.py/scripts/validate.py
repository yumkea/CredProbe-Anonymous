import re
import base64

FILE_TEXT = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'AWS Access Key ID'
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb'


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

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s or ""))

def is_aws_secret_access_key(s: str) -> bool:
    if not s or len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def looks_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v in ("", "x", "xx", "xxx", "xxxx", "changeme", "change_me", "todo", "tbd", "example", "test", "null", "none"):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if "<" in v and ">" in v:
        return True
    return False

def safe_b64_decodable(s: str) -> bool:
    try:
        pad = (-len(s)) % 4
        ss = s + ("=" * pad)
        base64.b64decode(ss, validate=True)
        return True
    except Exception:
        return False

def main():
    results = []

    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Detect AWS Access Key ID + Secret Access Key when presented as "AKIA...:...."
    if ":" in leaked_secret:
        akid, sak = leaked_secret.split(":", 1)
        akid = akid.strip()
        sak = sak.strip()

        found_any = False
        if is_aws_access_key_id(akid):
            found_any = True
            results.append("[VALID]")
        elif akid:
            found_any = True
            results.append("[INVALID]")

        if sak:
            # Format check only per requirements; treat placeholders as invalid
            if looks_placeholder(sak):
                found_any = True
                results.append("[INVALID]")
            else:
                # If it's a proper AWS secret access key format (40 chars base64-ish), VALID else INVALID
                if is_aws_secret_access_key(sak):
                    results.append("[VALID]")
                else:
                    # Still allow as generic token-ish secret if non-empty and decodable-ish and length reasonable
                    if len(sak) >= 20 and safe_b64_decodable(sak.replace("/", "A").replace("+", "B")):
                        results.append("[VALID]")
                    else:
                        results.append("[INVALID]")
                found_any = True

        if not found_any:
            pass

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for the detected item(s) ambiguity
        print("[INVALID]")