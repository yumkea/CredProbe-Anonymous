import re

def is_valid_e164(phone: str) -> bool:
    # E.164: + followed by 1-15 digits, cannot start with 0 after +
    return bool(re.fullmatch(r"\+[1-9]\d{1,14}", phone))

def main():
    try:
        text = "Yesterday I validated the US phone number for staging. The value is plus 14155552671, which the system has flagged as active. Rotation is scheduled for end of sprint.\n"
        found = []

        # Detect explicit "plus <digits>" phone mention
        m = re.search(r"\bplus\s+(\d{10,15})\b", text, flags=re.IGNORECASE)
        if m:
            digits = m.group(1)
            found.append("+" + digits)

        if not found:
            print("[NOT_FOUND]")
            return

        for phone in found:
            if is_valid_e164(phone):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; treat as invalid finding if anything goes wrong.
        print("[INVALID]")

if __name__ == "__main__":
    main()