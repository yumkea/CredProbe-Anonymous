import re
import base64

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
        "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v and "key" in v:
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid))

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret access keys are 40 chars in base64-like charset (A-Za-z0-9/+=)
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    # lightweight sanity: should be decodable as base64 when padded appropriately
    try:
        pad = (-len(sak)) % 4
        base64.b64decode((sak + ("=" * pad)).encode("ascii"), validate=False)
        return True
    except Exception:
        return False

def main():
    labels = []

    try:
        leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
        if leaked and ":" in leaked:
            akid, sak = leaked.split(":", 1)
            akid = akid.strip()
            sak = sak.strip()

            if is_placeholder(akid) or is_placeholder(sak):
                labels.append("[INVALID]")
                labels.append("[INVALID]")
            else:
                labels.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")
                labels.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

    except Exception:
        labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            if lab in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print(lab)
            else:
                print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")