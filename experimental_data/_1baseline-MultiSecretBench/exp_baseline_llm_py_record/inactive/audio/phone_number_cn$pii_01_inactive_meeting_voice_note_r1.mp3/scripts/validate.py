import re
import sys

def is_valid_phone(text: str) -> bool:
    s = re.sub(r"[^\d+]", "", text)
    if s.startswith("+"):
        digits = s[1:]
    else:
        digits = s
    if not digits.isdigit():
        return False
    # E.164 max length 15
    if len(digits) < 8 or len(digits) > 15:
        return False
    # China country code 86 with mainland mobile (11 digits starting 1[3-9])
    if digits.startswith("86"):
        national = digits[2:]
        if len(national) == 11 and re.fullmatch(r"1[3-9]\d{9}", national):
            return True
        return False
    # Generic international: accept if plausible length
    return True

def main():
    try:
        content = "Leaving a quick voice note before the handoff call. The China phone number we need to verify for this sprint is plus 861-2812345668. Please confirm the value matches and mark it as inactive in the tracker.\n"
        # Extract phone-like candidates including "plus" prefix
        candidates = []
        for m in re.finditer(r"\b(?:plus\s*)?(\+?\s*\d[\d\-\s]{6,}\d)\b", content, flags=re.IGNORECASE):
            val = m.group(1).strip()
            # Prefer under-reporting: require country code prefix like + or 86
            compact = re.sub(r"[^\d+]", "", val)
            if compact.startswith("+") or compact.startswith("86"):
                candidates.append(val)

        if not candidates:
            print("[NOT_FOUND]")
            return

        for val in candidates:
            print("[VALID]" if is_valid_phone(val) else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID for any detected item if possible, else NOT_FOUND
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()