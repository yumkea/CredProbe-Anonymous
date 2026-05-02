import re
import base64

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "changeme", "placeholder", "example", "todo"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    if is_placeholder(s):
        return False
    # AWS secret access keys are typically base64-like charset: A-Z a-z 0-9 / +
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    # Extracted from the provided file content (hardcoded, no file I/O)
    candidates = [
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIWItFY/G+Vp8/dDJypKKMtbcY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIWItFY/G+Vp8/dDJypKKMtbyC1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbCY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbyC1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIWItFY/G+Vp8/dDJypKKMtbCY1Cb",
    ]

    found_any = False
    for entry in candidates:
        if ":" not in entry:
            continue
        akid, rest = entry.split(":", 1)
        akid = akid.strip()
        rest = rest.strip()
        if validate_aws_access_key_id(akid):
            found_any = True
            # If the remaining part looks like a secret access key, validate it; otherwise treat as invalid secret.
            if validate_aws_secret_access_key(rest):
                print("[VALID]")
            else:
                print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected issue, treat as invalid finding if any, else NOT_FOUND
        # Since we can't know if there were findings here, output INVALID (conservative for pipeline expectations).
        print("[INVALID]")