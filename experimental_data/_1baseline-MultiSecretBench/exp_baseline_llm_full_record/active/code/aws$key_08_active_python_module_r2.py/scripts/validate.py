import re
import base64

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your-secret", "your_secret", "todo", "tbd", "xxx", "example", "<placeholder>",
        "placeholder", "test", "dummy"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace_me", "replace-me"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid))

def validate_aws_secret_access_key(sak: str) -> bool:
    if len(sak) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak))

def main():
    try:
        found = []

        # Extracted from file content
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

        # Detect AWS Access Key ID + Secret Access Key combo in leaked_secret
        if leaked_secret and ":" in leaked_secret:
            akid, sak = leaked_secret.split(":", 1)
            akid = akid.strip()
            sak = sak.strip()

            if validate_aws_access_key_id(akid):
                # Per instructions: format check only; no AWS API call
                found.append(True)
            else:
                found.append(False)

            if validate_aws_secret_access_key(sak) and (not is_placeholder(sak)):
                found.append(True)
            else:
                found.append(False)

        if not found:
            print("[NOT_FOUND]")
            return

        for ok in found:
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()