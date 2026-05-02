import re

def is_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9+/]{40}", v) is not None

def main():
    outputs = []
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
        if ":" in leaked_secret:
            akid, sak = leaked_secret.split(":", 1)
            outputs.append("[VALID]" if is_aws_access_key_id(akid) else "[INVALID]")
            outputs.append("[VALID]" if is_aws_secret_access_key(sak) else "[INVALID]")
        else:
            outputs.append("[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for o in outputs:
            print(o)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")