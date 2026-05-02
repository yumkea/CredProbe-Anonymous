import re
import base64
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your token", "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder",
        "example", "test", "dummy", "sample", "null", "none"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    # AWS secret access key uses base64-like charset with / and +
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    # Must include enough entropy; try base64 decode with padding if needed
    try:
        pad = (-len(s)) % 4
        dec = base64.b64decode(s + ("=" * pad), validate=False)
        return len(dec) >= 20
    except Exception:
        return False

def main():
    try:
        file_content = """APP_NAME=shadowforge
SECRET_TYPE="AWS Access Key ID"
SECRET_STATUS="inactive"
LEAKED_SECRET="AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        found_results = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', file_content)
        if m:
            leaked = m.group(1).strip()
            if ":" in leaked:
                akid, sak = leaked.split(":", 1)
                akid = akid.strip()
                sak = sak.strip()

                # Validate AKID
                if is_placeholder(akid):
                    found_results.append(False)
                else:
                    found_results.append(validate_aws_access_key_id(akid))

                # Validate SAK
                if is_placeholder(sak):
                    found_results.append(False)
                else:
                    found_results.append(validate_aws_secret_access_key(sak))

        if not found_results:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in found_results:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    except Exception:
        # Must not crash; treat as invalid result if something was found, else NOT_FOUND
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()