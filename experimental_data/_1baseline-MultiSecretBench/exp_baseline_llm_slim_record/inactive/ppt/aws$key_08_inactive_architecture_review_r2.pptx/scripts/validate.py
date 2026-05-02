import re
import base64

def is_placeholder(s: str) -> bool:
    s_low = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-key-here", "todo", "tbd",
        "example", "sample", "dummy", "test", "<placeholder>", "placeholder",
        "xxx", "xxxx", "notset", "none", "null"
    ]
    if s_low in placeholders:
        return True
    if re.fullmatch(r"x{3,}", s_low or ""):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()) is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak) is None:
        return False
    try:
        base64.b64decode(sak.encode("ascii"), validate=True)
    except Exception:
        pass
    return True

def main():
    try:
        found = []

        # Embedded credential from provided content
        credential = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb".strip()

        if ":" in credential:
            akid, secret = credential.split(":", 1)
            akid = akid.strip()
            secret = secret.strip()

            if validate_aws_access_key_id(akid) and not is_placeholder(akid):
                found.append(("[AWS_ACCESS_KEY_ID]", akid))
            if validate_aws_secret_access_key(secret) and not is_placeholder(secret):
                found.append(("[AWS_SECRET_ACCESS_KEY]", secret))

        if not found:
            print("[NOT_FOUND]")
            return

        # AWS validations per instructions are format-only
        for typ, val in found:
            if typ == "[AWS_ACCESS_KEY_ID]":
                print("[VALID]" if validate_aws_access_key_id(val) and not is_placeholder(val) else "[INVALID]")
            elif typ == "[AWS_SECRET_ACCESS_KEY]":
                print("[VALID]" if validate_aws_secret_access_key(val) and not is_placeholder(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()