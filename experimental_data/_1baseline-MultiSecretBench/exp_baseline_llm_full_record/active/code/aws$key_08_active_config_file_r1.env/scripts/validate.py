import re
import base64

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your token", "your_token", "todo", "tbd", "example", "sample", "test",
        "xxx", "xxxx", "<placeholder>", "placeholder", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    akid = akid.strip().strip('"').strip("'")
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip().strip('"').strip("'")
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    results = []

    leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
    if leaked and not is_placeholder(leaked):
        parts = leaked.split(":", 1)
        if len(parts) == 2:
            akid, sak = parts[0], parts[1]
            results.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")
            results.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")