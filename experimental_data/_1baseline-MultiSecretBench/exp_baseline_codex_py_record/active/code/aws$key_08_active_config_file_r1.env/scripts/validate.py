import re
import base64

def is_placeholder(v):
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "null", "none", "dummy", "sample"
    }
    return s in placeholders or s.startswith("your_")

def validate_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def validate_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    results = []
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        m = re.fullmatch(r"\s*([A-Z0-9]{20})\s*:\s*([A-Za-z0-9/+=]{40})\s*", leaked_secret)
        if m:
            akid = m.group(1)
            sk = m.group(2)
            if is_placeholder(akid):
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")
            if is_placeholder(sk):
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if validate_aws_secret_access_key(sk) else "[INVALID]")
        else:
            if leaked_secret.strip():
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