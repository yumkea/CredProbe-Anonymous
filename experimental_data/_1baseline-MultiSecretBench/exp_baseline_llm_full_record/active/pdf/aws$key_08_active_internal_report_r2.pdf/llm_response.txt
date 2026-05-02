import re
import base64
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your api key", "todo",
        "<placeholder>", "placeholder", "example", "test", "dummy", "xxxx", "xxxxx", "xxx",
        "redacted", "sample"
    ]
    return v in placeholders or any(p in v for p in ["your_", "your-", "your ", "replace_me", "replace-me", "replace me"])

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    # AWS secret access keys are typically base64-ish charset
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    # additional sanity: try base64 decode (may not always be padded, but this one is)
    try:
        base64.b64decode(s + "==", validate=False)
    except Exception:
        pass
    return True

def main():
    try:
        # Embedded content-derived credential
        exact = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        found_any = False

        # Detect AWS Access Key ID + Secret Access Key in combined form
        m = re.fullmatch(r"(AKIA[0-9A-Z]{16})\:([^\s]+)", exact.strip())
        if m:
            found_any = True
            akid = m.group(1)
            sak = m.group(2)

            # Validate AKID
            if is_placeholder(akid) or not validate_aws_access_key_id(akid):
                print("[INVALID]")
            else:
                print("[VALID]")

            # Validate Secret Access Key
            if is_placeholder(sak) or not validate_aws_secret_access_key(sak):
                print("[INVALID]")
            else:
                print("[VALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not raise; print INVALID per item absence of context
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)