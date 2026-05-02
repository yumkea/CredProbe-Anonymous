import re

def is_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
        parts = leaked.split(":")
        results = []
        if len(parts) == 2:
            akid, sak = parts[0], parts[1]
            results.append("[VALID]" if is_aws_access_key_id(akid) else "[INVALID]")
            results.append("[VALID]" if is_aws_secret_access_key(sak) else "[INVALID]")
        else:
            results.append("[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()