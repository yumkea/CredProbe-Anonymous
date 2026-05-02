import re

def is_aws_access_key_id(value: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", value) is not None

def is_aws_secret_access_key(value: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9+/]{40}", value) is not None

def main():
    results = []
    try:
        credential = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        if ":" in credential:
            access_key, secret_key = credential.split(":", 1)
            results.append("[VALID]" if is_aws_access_key_id(access_key) else "[INVALID]")
            results.append("[VALID]" if is_aws_secret_access_key(secret_key) else "[INVALID]")
        else:
            results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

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