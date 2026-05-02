import re
import sys

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def is_aws_secret_access_key(s: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    outputs = []

    leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    if ":" in leaked:
        akid, sak = leaked.split(":", 1)
        ok_akid = is_aws_access_key_id(akid.strip())
        ok_sak = is_aws_secret_access_key(sak.strip())
        outputs.append("[VALID]" if (ok_akid and ok_sak) else "[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)