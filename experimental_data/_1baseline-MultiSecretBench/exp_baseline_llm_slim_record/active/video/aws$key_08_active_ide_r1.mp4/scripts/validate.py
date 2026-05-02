import re
import base64

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s or ""))

def is_aws_secret_access_key(s: str) -> bool:
    if not s or len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return True

def validate_aws_pair(leaked: str) -> bool:
    if ":" not in leaked:
        return False
    akid, sak = leaked.split(":", 1)
    akid = akid.strip()
    sak = sak.strip()
    if re.search(r"\s", sak):
        return False
    return is_aws_access_key_id(akid) and is_aws_secret_access_key(sak)

def main():
    try:
        candidates = [
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMt bCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcYC1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbcY1Cb",
        ]

        found_any = False
        for c in candidates:
            found_any = True
            if validate_aws_pair(c):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()