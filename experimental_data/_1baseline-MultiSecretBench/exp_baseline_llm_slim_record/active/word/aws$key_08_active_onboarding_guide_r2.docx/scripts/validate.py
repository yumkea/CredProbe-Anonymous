import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "redacted"
    ]
    if v in placeholders:
        return True
    if "your_" in v and "key" in v:
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    # Common AWS secret access key characteristics: 40 chars base64-like set
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        # Not required to decode, but a quick sanity check:
        base64.b64decode(sak + "==", validate=False)
    except Exception:
        pass
    return True

def main():
    try:
        found = 0

        # Extracted from provided file content:
        combined = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        if combined and ":" in combined:
            akid, sak = combined.split(":", 1)
            akid = akid.strip()
            sak = sak.strip()

            # Validate AKID (format check only)
            found += 1
            if is_placeholder(akid):
                print("[INVALID]")
            else:
                print("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")

            # Validate Secret Access Key (format check)
            found += 1
            if is_placeholder(sak):
                print("[INVALID]")
            else:
                print("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

        if found == 0:
            print("[NOT_FOUND]")

    except Exception:
        # Must not crash; treat as invalid finding if something unexpected happens.
        # If no findings were printed before exception, still avoid ERROR by printing INVALID.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)