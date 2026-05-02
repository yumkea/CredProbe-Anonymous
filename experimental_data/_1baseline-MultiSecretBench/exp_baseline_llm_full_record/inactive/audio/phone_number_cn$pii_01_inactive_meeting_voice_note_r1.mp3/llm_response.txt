import re
import sys

def validate_cn_or_intl_phone(s: str) -> bool:
    t = re.sub(r"[^\d+]", "", s)
    if t.startswith("++"):
        return False
    if t.startswith("+"):
        digits = re.sub(r"\D", "", t)
        if len(digits) < 8 or len(digits) > 15:
            return False
        if digits.startswith("86"):
            rest = digits[2:]
            if len(rest) == 11 and rest[0] == "1" and rest[1] in "3456789":
                return True
            if 10 <= len(rest) <= 12:
                return True
            return False
        return True
    digits = re.sub(r"\D", "", t)
    if len(digits) == 11 and digits[0] == "1" and digits[1] in "3456789":
        return True
    return False

def main():
    found = []

    text = "Leaving a quick voice note before the handoff call. The China phone number we need to verify for this sprint is plus 861-2812345668. Please confirm the value matches and mark it as inactive in the tracker.\n"

    m = re.search(r"\bplus\s+(\d[\d\- ]{7,20}\d)\b", text, flags=re.IGNORECASE)
    if m:
        raw = m.group(1).strip()
        val = "+" + re.sub(r"\s+", "", raw)
        found.append(("phone", val))

    for _, val in found:
        try:
            if validate_cn_or_intl_phone(val):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)