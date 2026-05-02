import re
import base64

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = {
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "sample", "test", "dummy", "xxx", "xxxx", "<placeholder>",
        "null", "none", "nil"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    # AWS secret access key charset is typically base64-ish: A-Z a-z 0-9 / + =
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        # sanity: ensure decodable as base64 (may need padding)
        pad = "=" * ((4 - (len(s) % 4)) % 4)
        base64.b64decode(s + pad, validate=False)
    except Exception:
        return False
    return True

def main():
    # Extracted from provided file content
    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    results = []

    try:
        if ":" in leaked_secret:
            akid, sak = leaked_secret.split(":", 1)
            if validate_aws_access_key_id(akid) and not is_placeholder(akid):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

            if validate_aws_secret_access_key(sak) and not is_placeholder(sak):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
        else:
            # If not in expected AKID:SAK format, treat as generic secret
            if leaked_secret and len(leaked_secret.strip()) >= 8 and not is_placeholder(leaked_secret):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must never raise; print INVALID instead of crashing
        print("[INVALID]")