import re

def is_international_phone(s: str) -> bool:
    s = s.strip()
    if not s.startswith("+"):
        return False
    digits = re.sub(r"\D", "", s)
    # E.164 max 15 digits; min reasonable 8
    if not (8 <= len(digits) <= 15):
        return False
    # country code cannot start with 0
    if digits[0] == "0":
        return False
    return True

def main():
    text = "Leaving a quick voice note before the handoff call. The US phone number we need to verify for this sprint is plus 11115552671. Please confirm the value matches and mark it as inactive in the tracker.\n"
    findings = []

    # Detect explicit "plus <digits>" phone mention
    m = re.search(r"\bplus\s+(\d{8,15})\b", text, flags=re.IGNORECASE)
    if m:
        raw_digits = m.group(1)
        phone = "+" + raw_digits
        findings.append(("phone", phone))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "phone":
                print("[VALID]" if is_international_phone(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")