import re
import base64
import binascii

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder", "sample", "dummy"
    ]
    return v in placeholders or v.startswith("example_") or v.endswith("_example")

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    try:
        base64.b64decode(s.encode("ascii"), validate=True)
        return True
    except Exception:
        return False

def main():
    outputs = []
    try:
        leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
        if leaked and ":" in leaked:
            akid, sak = leaked.split(":", 1)
            akid = akid.strip()
            sak = sak.strip()

            # Validate AWS Access Key ID
            if is_placeholder(akid):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")

            # Validate AWS Secret Access Key
            if is_placeholder(sak):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    main()