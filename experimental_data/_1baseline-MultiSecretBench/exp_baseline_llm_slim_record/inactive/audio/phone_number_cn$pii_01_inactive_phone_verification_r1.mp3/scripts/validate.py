import re
import sys

def is_valid_cn_or_international_phone(s: str) -> bool:
    # Normalize: keep digits and leading +
    t = s.strip()
    has_plus = t.startswith("+")
    digits = re.sub(r"\D", "", t)

    # E.164 general: 8 to 15 digits (without +, we still accept)
    if not (8 <= len(digits) <= 15):
        return False

    # Specifically validate China +86 number patterns if country code present or obvious length
    if digits.startswith("86"):
        national = digits[2:]
        # Mainland mobile: 11 digits starting with 1[3-9]
        if len(national) == 11 and re.fullmatch(r"1[3-9]\d{9}", national):
            return True
        # Mainland landline (len 10-12) area code 2-4 digits, subscriber 7-8 digits
        if 10 <= len(national) <= 12 and re.fullmatch(r"(0?\d{2,4})\d{7,8}", national):
            return True
        # Otherwise accept as plausible China number if within reasonable length
        return 10 <= len(national) <= 12

    # If no explicit country code, accept as generic international if length ok
    # But be conservative: require either + sign or length >= 10
    if has_plus or len(digits) >= 10:
        return True
    return False

def main():
    try:
        text = "Support agent, could you please confirm your China phone number for account verification? The value we have on record is plus 861 281 2345668. Is that correct?\n"
        # Detect phone-like sequences with "plus" or leading +
        candidates = set()

        for m in re.finditer(r"\bplus\s+([0-9][0-9\s\-().]{6,}[0-9])\b", text, flags=re.IGNORECASE):
            candidates.add("+" + re.sub(r"\s+", " ", m.group(1)).strip())

        for m in re.finditer(r"(?<!\w)\+?[0-9][0-9\s\-().]{6,}[0-9](?!\w)", text):
            s = m.group(0).strip()
            # Avoid matching generic numbers too easily; require either '+' or '86' prefix when digits extracted
            digits = re.sub(r"\D", "", s)
            if s.startswith("+") or digits.startswith("86"):
                candidates.add(s)

        if not candidates:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for cand in sorted(candidates):
            sys.stdout.write("[VALID]\n" if is_valid_cn_or_international_phone(cand) else "[INVALID]\n")

    except Exception:
        # Must not crash; treat as invalid finding if something went wrong
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()