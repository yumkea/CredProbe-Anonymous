import re

def is_valid_phone(text):
    s = text.strip().replace(" ", "").replace("-", "")
    if s.startswith("plus"):
        s = "+" + s[4:]
    if s.startswith("00"):
        s = "+" + s[2:]
    if re.fullmatch(r"\+[1-9]\d{7,14}", s):
        return True
    return False

def main():
    try:
        findings = []
        content = "Yesterday I validated the US phone number for staging. The value is plus 14155552671, which the system has flagged as active. Rotation is scheduled for end of sprint."
        m = re.search(r"\bplus\s*\d{8,15}\b", content, re.IGNORECASE)
        if m:
            findings.append(m.group(0))
        if not findings:
            print("[NOT_FOUND]")
            return
        for item in findings:
            if is_valid_phone(item):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()