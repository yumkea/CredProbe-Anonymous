import re

def is_international_phone(s: str) -> bool:
    v = re.sub(r'[\s\-\(\)]', '', s)
    return re.fullmatch(r'^\+?[1-9]\d{7,14}$', v) is not None

def main():
    try:
        text = "Leaving a quick voice note before the handoff call. The US phone number we need to verify for this sprint is plus 11115552671. Please confirm the value matches and mark it as inactive in the tracker."
        found = []

        # Extract explicit "plus <digits>" pattern
        for m in re.finditer(r'\bplus\s+(\d{8,15})\b', text, flags=re.IGNORECASE):
            found.append("+" + m.group(1))

        # Fallback generic international number extraction
        if not found:
            for m in re.finditer(r'(?<!\w)(\+?\d[\d\-\s\(\)]{7,20}\d)(?!\w)', text):
                found.append(m.group(1))

        if not found:
            print("[NOT_FOUND]")
            return

        for ph in found:
            if is_international_phone(ph):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()