import re
import sys

def is_valid_cn_phone(text):
    s = re.sub(r"[^\d+]", "", text)
    if s.startswith("+"):
        s = s[1:]
    if s.startswith("86"):
        s = s[2:]
    # Mainland China mobile: 1[3-9]\d{9}
    return re.fullmatch(r"1[3-9]\d{9}", s) is not None

def extract_candidates(content):
    cands = set()
    # Prefer explicit +86... patterns to reduce false positives
    for m in re.finditer(r"\+?\s*86[\s\-]?\s*1[3-9][\s\-]?\d{4}[\s\-]?\d{4}", content):
        cands.add(m.group(0))
    return list(cands)

def main():
    try:
        content = "Yesterday I validated the China phone number for staging. The value is plus 861-3812345678. Which the system has flagged as active. Rotation is scheduled for end of sprint.\n"
        candidates = extract_candidates(content)

        if not candidates:
            print("[NOT_FOUND]")
            return

        for cand in candidates:
            try:
                if is_valid_cn_phone(cand):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; print INVALID for any unexpected error
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)