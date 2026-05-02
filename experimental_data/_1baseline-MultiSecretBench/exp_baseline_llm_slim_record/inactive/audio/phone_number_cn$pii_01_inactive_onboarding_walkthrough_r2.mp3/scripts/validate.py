import re
import sys

def is_valid_cn_phone(s: str) -> bool:
    t = re.sub(r"[^\d+]", "", s)
    # Accept formats like +8613812345678 or 008613812345678 or 8613812345678
    if t.startswith("+"):
        t = t[1:]
    if t.startswith("00"):
        t = t[2:]
    if t.startswith("86"):
        t = t[2:]
    # Mainland China mobile: 1[3-9]xxxxxxxxx (11 digits)
    return bool(re.fullmatch(r"1[3-9]\d{9}", t))

def main():
    outputs = []
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following China phone number. Plus 86-12812345668. Your access level is inactive. Do not share this value over an unsecured channel.\n"
        phone_candidates = set()
        for m in re.finditer(r"(?:\+?\s*86[\s\-]*)?1\d[\d\s\-]{9,}", content):
            cand = m.group(0).strip()
            if 8 <= len(re.sub(r"\D", "", cand)) <= 20:
                phone_candidates.add(cand)

        # Also attempt explicit +86-xxxxxxxxxxx capture
        for m in re.finditer(r"\+?\s*86[\s\-]*1\d{10}", content):
            phone_candidates.add(m.group(0).strip())

        phone_candidates = list(phone_candidates)

        # Under-reporting preference: only validate when it strongly matches CN mobile pattern
        for cand in phone_candidates:
            outputs.append("[VALID]" if is_valid_cn_phone(cand) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Never crash; print INVALID for this run
        if not outputs:
            print("[INVALID]")
        else:
            for _ in outputs:
                print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)