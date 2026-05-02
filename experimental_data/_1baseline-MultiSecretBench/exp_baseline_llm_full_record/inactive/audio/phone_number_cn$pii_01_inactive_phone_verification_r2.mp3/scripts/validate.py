import re
import sys

def is_cn_mobile(num: str) -> bool:
    digits = re.sub(r"\D", "", num)
    if digits.startswith("86") and len(digits) == 13:
        digits = digits[2:]
    return bool(re.fullmatch(r"1[3-9]\d{9}", digits))

def is_international_e164_like(num: str) -> bool:
    s = num.strip()
    if not s.startswith("+"):
        return False
    digits = re.sub(r"\D", "", s)
    return 8 <= len(digits) <= 15

def main():
    try:
        text = "Verification Officer. As part of our security check, I will read back the China phone number. Plus 86-12812345668. Please confirm this matches your records. The account is currently inactive."
        found = []

        # Phone detection (lenient): explicit +86 / Plus 86 patterns with digits
        phone_candidates = set()
        for m in re.finditer(r"(\+\s*86[\s\-]?\d[\d\-\s]{8,}\d)", text, flags=re.IGNORECASE):
            phone_candidates.add(m.group(1))
        for m in re.finditer(r"\b(?:plus\s*)?86[\s\-]?\d[\d\-\s]{8,}\d\b", text, flags=re.IGNORECASE):
            phone_candidates.add(m.group(0))

        for cand in phone_candidates:
            if is_cn_mobile(cand) or is_international_e164_like(cand):
                found.append(("phone", cand))

        if not found:
            print("[NOT_FOUND]")
            return

        # Validate each found item; for PII phone we do local format checks only
        for typ, val in found:
            if typ == "phone":
                if is_cn_mobile(val) or is_international_e164_like(val):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)