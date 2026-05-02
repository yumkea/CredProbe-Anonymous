import re

def is_valid_international_phone(raw: str) -> bool:
    s = raw.strip().replace(" ", "")
    if s.lower().startswith("plus"):
        s = "+" + s[4:]
    if not re.fullmatch(r"\+[1-9]\d{7,14}", s):
        return False
    digits = s[1:]
    if len(set(digits)) <= 2:
        return False
    return True

def main():
    try:
        text = "Yesterday I validated the US phone number for staging. The value is plus 11115552671, which the system has flagged as inactive. Rotation is scheduled for end of sprint."
        candidates = re.findall(r"(?:\bplus\s*)?[+]?\d[\d\s-]{7,20}\d", text, flags=re.IGNORECASE)

        found = False
        for c in candidates:
            normalized = c.strip()
            if normalized.lower().startswith("plus"):
                normalized = "+" + normalized[4:]
            normalized = normalized.replace(" ", "").replace("-", "")
            if normalized.startswith("+"):
                found = True
                if is_valid_international_phone(c):
                    print("[VALID]")
                else:
                    print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()