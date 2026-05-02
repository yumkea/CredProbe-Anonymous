import re
import sys

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s or ""))

def is_aws_secret_access_key(s: str) -> bool:
    # AWS Secret Access Key is 40 chars from base64-ish charset (letters, digits, /, +)
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s or ""))

def validate_leaked_secret(value: str) -> str:
    try:
        v = (value or "").strip()
        if ":" in v:
            akid, sak = v.split(":", 1)
        else:
            akid, sak = v, ""

        # Embedded samples include spaces inside the secret; treat as invalid.
        if " " in v or "\t" in v or "\n" in v or "\r" in v:
            return "[INVALID]"

        if is_aws_access_key_id(akid) and is_aws_secret_access_key(sak):
            # Per requirements: AWS keys validated by format only.
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    # Hardcoded extracted values from provided file content (deduplicated).
    candidates = [
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMtbcY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMt bCY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMt bCY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMtbcYC1Cb",
    ]

    found_any = False
    outputs = []
    seen = set()
    for c in candidates:
        c_norm = c.strip()
        if c_norm in seen:
            continue
        seen.add(c_norm)
        if "AKIA" in c_norm:
            found_any = True
            outputs.append(validate_leaked_secret(c_norm))

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID on any runtime error.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)