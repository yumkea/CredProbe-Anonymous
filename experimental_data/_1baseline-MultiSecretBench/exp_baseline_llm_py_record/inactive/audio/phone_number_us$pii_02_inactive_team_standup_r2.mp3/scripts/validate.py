import re
import sys

def is_valid_e164(phone: str) -> bool:
    # E.164: '+' followed by 1-15 digits, first digit non-zero
    return bool(re.fullmatch(r"\+[1-9]\d{1,14}", phone))

def main():
    try:
        text = "Yesterday I validated the US phone number for staging. The value is plus 11115552671, which the system has flagged as inactive. Rotation is scheduled for end of sprint.\n"
        found_any = False
        outputs = []

        # Detect "plus 11115552671" style
        m = re.search(r"\bplus\s+(\d{7,15})\b", text, flags=re.IGNORECASE)
        if m:
            found_any = True
            digits = m.group(1)
            # Treat as international with implied '+'
            phone = "+" + digits
            outputs.append("[VALID]" if is_valid_e164(phone) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)

    except Exception:
        # Must not crash; print INVALID per validation item expectation
        print("[INVALID]")

if __name__ == "__main__":
    main()