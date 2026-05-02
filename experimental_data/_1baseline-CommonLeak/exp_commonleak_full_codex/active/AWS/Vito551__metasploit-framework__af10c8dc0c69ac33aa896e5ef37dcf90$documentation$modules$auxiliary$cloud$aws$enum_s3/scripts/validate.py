import re

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "dummy", "sample", "access_key_id", "secret_access_key"
    }
    return s in placeholders or "example" in s

def validate_aws_access_key_id(v):
    if is_placeholder(v):
        return False
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def validate_aws_secret_access_key(v):
    if is_placeholder(v):
        return False
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    results = []
    try:
        text = """
An example `ACCESS_KEY_ID` would be `AKIA6JPIPW7QDHGGKQWU`
An example `SECRET_ACCESS_KEY` would be `188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb`.
"""
        access_keys = set(re.findall(r"\bAKIA[0-9A-Z]{16}\b", text))
        secret_keys = set(re.findall(r"\b[A-Za-z0-9/+=]{40}\b", text))

        for k in sorted(access_keys):
            results.append("[VALID]" if validate_aws_access_key_id(k) else "[INVALID]")

        for s in sorted(secret_keys):
            results.append("[VALID]" if validate_aws_secret_access_key(s) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Per requirement: never crash; print INVALID on runtime issues
        if not results:
            print("[INVALID]")
        else:
            for _ in results:
                print("[INVALID]")

if __name__ == "__main__":
    main()