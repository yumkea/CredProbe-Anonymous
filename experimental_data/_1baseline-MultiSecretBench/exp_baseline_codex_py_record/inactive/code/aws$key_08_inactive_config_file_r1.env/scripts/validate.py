import re

def is_aws_access_key_id(value: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", value or "") is not None

def is_aws_secret_access_key(value: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", value or "") is not None

def is_placeholder(value: str) -> bool:
    v = (value or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null", "undefined"
    }
    return v in placeholders or "your_" in v or "placeholder" in v

def main():
    results = []
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

        if ":" in leaked_secret:
            access_key_id, secret_key = leaked_secret.split(":", 1)

            if is_placeholder(access_key_id) or is_placeholder(secret_key):
                results.append("[INVALID]")
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if is_aws_access_key_id(access_key_id) else "[INVALID]")
                results.append("[VALID]" if is_aws_secret_access_key(secret_key) else "[INVALID]")
        else:
            # If malformed combined credential, treat as invalid detection
            results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        if results:
            for _ in results:
                print("[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    main()