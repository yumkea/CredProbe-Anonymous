import re
import base64
import requests

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def is_aws_secret_access_key(s: str) -> bool:
    if not isinstance(s, str):
        return False
    if len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def validate_aws_pair(access_key: str, secret_key: str) -> bool:
    # Per instructions: Do NOT call AWS API. Format check only.
    return is_aws_access_key_id(access_key) and is_aws_secret_access_key(secret_key)

def main():
    found = 0
    try:
        leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):(.{40})", leaked.strip())
        if m:
            found += 1
            akid, sak = m.group(1), m.group(2)
            print("[VALID]" if validate_aws_pair(akid, sak) else "[INVALID]")
        if found == 0:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; mark detected items invalid, or not_found if none detected
        if found == 0:
            print("[NOT_FOUND]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    main()