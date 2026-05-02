import re
import sys

def is_valid_e164(num: str) -> bool:
    if not num.startswith("+"):
        return False
    digits = num[1:]
    if not digits.isdigit():
        return False
    if not (8 <= len(digits) <= 15):
        return False
    if digits[0] == "0":
        return False
    return True

def main():
    try:
        text = "Yesterday I validated the US phone number for staging. The value is plus 14155552671, which the system has flagged as active. Rotation is scheduled for end of sprint.\n"
        found = []

        # Detect "plus <digits>" phone pattern (US example in text)
        for m in re.finditer(r"\bplus\s+(\d{8,15})\b", text, flags=re.IGNORECASE):
            found.append("+" + m.group(1))

        # Also detect explicit E.164
        for m in re.finditer(r"\+([1-9]\d{7,14})\b", text):
            found.append("+" + m.group(1))

        # De-duplicate while preserving order
        seen = set()
        phones = []
        for p in found:
            if p not in seen:
                seen.add(p)
                phones.append(p)

        if not phones:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for p in phones:
            sys.stdout.write("[VALID]\n" if is_valid_e164(p) else "[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()