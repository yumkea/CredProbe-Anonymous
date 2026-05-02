import re

def is_valid_international_phone(text):
    s = re.sub(r"[^\d+]", "", text.strip())
    if s.startswith("00"):
        s = "+" + s[2:]
    m = re.fullmatch(r"\+([1-9]\d{7,14})", s)
    if not m:
        return False
    digits = m.group(1)
    if len(set(digits)) == 1:
        return False
    return True

def main():
    try:
        content = "Leaving a quick voice note before the handoff call. The US phone number we need to verify for this sprint is plus 11115552671. Please confirm the value matches and mark it as inactive in the tracker."
        found = []

        for match in re.finditer(r"\bplus\s+(\d{8,15})\b", content, flags=re.IGNORECASE):
            raw = match.group(1)
            found.append("+" + raw)

        if not found:
            print("[NOT_FOUND]")
            return

        for phone in found:
            if is_valid_international_phone(phone):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()