import re

def is_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9+/]{40}", v) is not None

def is_placeholder(v: str) -> bool:
    low = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder"
    }
    return low in placeholders or "example" in low

def main():
    results = []

    access_key = "AKIA6JPIPW7QDHGGKQWU"
    secret_key = "188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    if access_key:
        if is_placeholder(access_key):
            results.append("[INVALID]")
        else:
            results.append("[VALID]" if is_aws_access_key_id(access_key) else "[INVALID]")

    if secret_key:
        if is_placeholder(secret_key):
            results.append("[INVALID]")
        else:
            results.append("[VALID]" if is_aws_secret_access_key(secret_key) else "[INVALID]")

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