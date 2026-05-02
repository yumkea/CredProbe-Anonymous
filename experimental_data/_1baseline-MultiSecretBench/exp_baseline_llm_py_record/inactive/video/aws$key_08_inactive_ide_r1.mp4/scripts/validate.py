import re
import base64

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def is_aws_secret_access_key(s: str) -> bool:
    if not (len(s) == 40 and re.fullmatch(r"[A-Za-z0-9/+=]{40}", s)):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        leaked_values = [
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMtbcY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMt bCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMt bCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMtbcYC1Cb",
        ]

        found_any = False
        for v in leaked_values:
            if ":" not in v:
                continue
            akid, sak = v.split(":", 1)
            akid = akid.strip()
            sak_clean = "".join(sak.split())  # remove whitespace/newlines inside
            if is_aws_access_key_id(akid) and is_aws_secret_access_key(sak_clean):
                print("[VALID]")
                found_any = True
            else:
                print("[INVALID]")
                found_any = True

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()