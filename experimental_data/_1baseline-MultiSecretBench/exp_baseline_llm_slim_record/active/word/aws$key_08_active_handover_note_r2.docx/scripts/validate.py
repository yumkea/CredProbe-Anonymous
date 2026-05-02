import re
import base64
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>", "placeholder",
        "not_a_real_key", "dummy", "redacted"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace", "dummy", "example", "sample"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s.encode("ascii"), validate=True)
        return True
    except Exception:
        return False

def main():
    try:
        found_any = False

        # Extracted from provided file content:
        # "Exact Credential: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        combined = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        if combined and not is_placeholder(combined):
            parts = combined.split(":", 1)
            if len(parts) == 2:
                akid, sak = parts[0], parts[1]
                # Validate AKID and Secret Access Key by format only (per instructions).
                found_any = True
                print("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")

                found_any = True
                print("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")

    except Exception:
        # Must not crash; print INVALID for any unexpected runtime issue.
        print("[INVALID]")

if __name__ == "__main__":
    main()