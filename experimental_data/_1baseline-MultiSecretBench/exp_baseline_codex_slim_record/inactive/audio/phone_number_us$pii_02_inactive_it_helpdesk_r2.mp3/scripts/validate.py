import re

def is_international_phone(text):
    digits = re.sub(r"\D", "", text)
    if text.strip().startswith("+") and 8 <= len(digits) <= 15:
        return True
    return False

def main():
    try:
        content = "Hi, you have reached the IT support line. For ticket resolution, the US phone number has been set to plus 11115552671. Current classification in the portal is inactive. Please rotate after confirming."
        found = []

        m = re.search(r"\bplus\s+(\d{8,15})\b", content, flags=re.IGNORECASE)
        if m:
            candidate = "+" + m.group(1)
            found.append(candidate)

        for p in re.findall(r"\+\d{8,15}\b", content):
            if p not in found:
                found.append(p)

        if not found:
            print("[NOT_FOUND]")
            return

        for phone in found:
            if is_international_phone(phone):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()