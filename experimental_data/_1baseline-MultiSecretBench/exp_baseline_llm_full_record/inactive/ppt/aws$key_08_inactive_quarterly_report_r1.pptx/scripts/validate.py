import re
import base64

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder", "test"
    ]
    return v in placeholders or any(p in v for p in ["your_", "your-", "replace_me"])

def valid_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def valid_aws_secret_access_key(sak: str) -> bool:
    v = sak.strip()
    if len(v) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", v))

def main():
    outputs = []

    try:
        credential = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
        if credential and ":" in credential:
            akid, sak = credential.split(":", 1)
            if is_placeholder(akid) or is_placeholder(sak):
                outputs.append("[INVALID]")
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if valid_aws_access_key_id(akid) else "[INVALID]")
                outputs.append("[VALID]" if valid_aws_secret_access_key(sak) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    main()