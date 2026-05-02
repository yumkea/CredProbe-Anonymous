import re, base64, json, socket
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme","change_me","your_key_here","your_api_key_here","yourtokenhere","your_token_here",
        "todo","tbd","example","test","dummy","placeholder","<placeholder>","xxxx","xxx","none","null"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    labels = []

    # Extracted from provided text content
    akid = "AKIA6JPIPW7QDHGGKQWU"
    sak = "188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    try:
        if akid and sak:
            if is_placeholder(akid) or is_placeholder(sak):
                labels.append("[INVALID]")
            else:
                ok = validate_aws_access_key_id(akid) and validate_aws_secret_access_key(sak)
                labels.append("[VALID]" if ok else "[INVALID]")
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
        # Must not crash; on any unexpected error, treat as invalid finding if any, else not found.
        print("[INVALID]")