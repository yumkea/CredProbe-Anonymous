import re
import sys

def is_valid_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def is_valid_aws_secret_access_key(s: str) -> bool:
    v = s.strip()
    if " " in v or "\t" in v or "\n" in v or "\r" in v:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", v))

def validate_aws_pair(leaked: str) -> bool:
    if ":" not in leaked:
        return False
    akid, sak = leaked.split(":", 1)
    return is_valid_aws_access_key_id(akid) and is_valid_aws_secret_access_key(sak)

def main() -> None:
    try:
        candidates = [
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMtbcY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMt bCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMtbcYC1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMt bCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMt bCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMtbcYC1Cb",
        ]

        seen = set()
        results = []
        for c in candidates:
            if c in seen:
                continue
            seen.add(c)
            results.append("[VALID]" if validate_aws_pair(c) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
            return

        for r in results:
            print(r)
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)