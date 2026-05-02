import re
import base64

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "null", "none"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["<", ">", "placeholder", "example", "changeme", "your_"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    # AWS secret key is typically base64-ish with /+= allowed
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    # Additional sanity: try base64-decode (may fail for some valid keys due to padding variability, so be lenient)
    try:
        base64.b64decode(s + "==", validate=False)
    except Exception:
        pass
    return True

def main():
    findings = []

    leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
    if leaked and not is_placeholder(leaked):
        if ":" in leaked:
            akid, sak = leaked.split(":", 1)
            if validate_aws_access_key_id(akid) and validate_aws_secret_access_key(sak):
                findings.append("[VALID]")
            else:
                findings.append("[INVALID]")
        else:
            # Single token; treat as generic secret
            findings.append("[VALID]" if (len(leaked.strip()) >= 8 and not is_placeholder(leaked)) else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; mark as invalid if anything unexpected happens
        print("[INVALID]")