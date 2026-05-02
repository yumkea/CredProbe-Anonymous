import re
import base64
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your-secret", "your_secret", "todo", "tbd", "xxx", "xxxx", "example",
        "<placeholder>", "placeholder", "test", "dummy", "sample"
    ]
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
    if is_placeholder(s):
        return False
    allowed = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789/+=")
    if any(c not in allowed for c in s):
        return False
    # Try base64 decode; AWS secret isn't guaranteed to be valid base64, so accept if charset+len match.
    try:
        base64.b64decode(s + "==", validate=False)
    except Exception:
        pass
    return True

def main():
    try:
        leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        found_any = False
        outputs = []

        # Detect AWS Access Key ID + Secret Access Key pattern in leaked value
        m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):(.+)", leaked.strip())
        if m:
            found_any = True
            akid = m.group(1)
            sak = m.group(2)

            outputs.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")
            outputs.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)
    except Exception:
        # Must not crash; treat as invalid finding if something went wrong.
        # If we somehow got here without producing outputs, still output a single INVALID.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()