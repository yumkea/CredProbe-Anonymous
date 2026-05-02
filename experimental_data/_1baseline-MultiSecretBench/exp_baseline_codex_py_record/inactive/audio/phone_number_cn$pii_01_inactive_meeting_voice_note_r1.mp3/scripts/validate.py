import re

def is_valid_cn_or_international_phone(s: str) -> bool:
    digits = re.sub(r"\D", "", s)
    if digits.startswith("86") and len(digits) == 13:
        mobile = digits[2:]
        return bool(re.fullmatch(r"1[3-9]\d{9}", mobile))
    if s.strip().startswith("+"):
        return 8 <= len(digits) <= 15
    return False

def main():
    try:
        text = "Leaving a quick voice note before the handoff call. The China phone number we need to verify for this sprint is plus 861-2812345668. Please confirm the value matches and mark it as inactive in the tracker."
        found = False

        phone_candidates = set()
        for m in re.finditer(r"(?:\+?\d[\d\-\s]{6,}\d)", text):
            cand = m.group(0).strip()
            if any(ch.isdigit() for ch in cand):
                phone_candidates.add(cand)

        # Also capture "plus " phrasing
        for m in re.finditer(r"\bplus\s+([0-9][0-9\-\s]{6,}[0-9])\b", text, re.IGNORECASE):
            phone_candidates.add("+" + m.group(1).strip())

        for phone in sorted(phone_candidates):
            found = True
            if is_valid_cn_or_international_phone(phone):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()