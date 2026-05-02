import re
import base64

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key", "todo",
        "<placeholder>", "placeholder", "example", "sample", "test", "xxx", "redacted"
    ]
    if s2 in placeholders:
        return True
    if any(p in s2 for p in ["your_", "your-", "replace", "changeme", "todo", "example"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()) is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    if re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is None:
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    outputs = []
    try:
        exact_credential = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        s = exact_credential.strip()

        # Detect AWS Access Key ID + Secret Access Key pair (AKIA...:....)
        m = re.fullmatch(r"(AKIA[0-9A-Z]{16})\s*:\s*([^\s]+)", s)
        if m:
            akid = m.group(1)
            sak = m.group(2)

            # Access Key ID: format check only per requirements
            if is_placeholder(akid):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")

            # Secret Access Key: format check
            if is_placeholder(sak):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)
    except Exception:
        # Must not crash; print invalid for any unexpected error
        if outputs:
            for _ in outputs:
                print("[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    main()