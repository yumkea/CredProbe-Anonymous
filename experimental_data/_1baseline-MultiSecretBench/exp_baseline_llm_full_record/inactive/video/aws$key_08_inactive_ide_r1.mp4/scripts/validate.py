import re
import sys

def is_valid_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def is_valid_aws_secret_access_key(s: str) -> bool:
    if " " in s or "\t" in s or "\n" in s or "\r" in s:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    try:
        leaked_secrets = [
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMtbcY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMt bCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMt bCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMtbcYC1Cb",
        ]

        found_any = False
        for ls in leaked_secrets:
            if ":" not in ls:
                continue
            akid, sak = ls.split(":", 1)
            found_any = True
            if is_valid_aws_access_key_id(akid) and is_valid_aws_secret_access_key(sak):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")

    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)