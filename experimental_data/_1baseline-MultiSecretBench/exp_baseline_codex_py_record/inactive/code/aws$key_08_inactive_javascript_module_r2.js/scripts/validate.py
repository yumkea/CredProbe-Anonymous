import re

def is_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    labels = []
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
        if ":" in leaked_secret:
            akid, sak = leaked_secret.split(":", 1)
            labels.append("[VALID]" if is_aws_access_key_id(akid) else "[INVALID]")
            labels.append("[VALID]" if is_aws_secret_access_key(sak) else "[INVALID]")
    except Exception:
        labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for l in labels:
            print(l)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")