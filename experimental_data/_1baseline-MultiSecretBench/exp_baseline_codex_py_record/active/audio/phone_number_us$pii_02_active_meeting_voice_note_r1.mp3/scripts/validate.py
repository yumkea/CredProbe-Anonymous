import re

def is_placeholder(v: str) -> bool:
    p = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "na", "n/a", "none", "null"
    }
    return p in placeholders

def validate_phone(phone: str) -> bool:
    s = phone.strip()
    if is_placeholder(s):
        return False
    digits = re.sub(r"\D", "", s)
    # E.164-like: 8-15 digits, optional leading +
    if not re.fullmatch(r"\+?[0-9\-\s\(\)]{8,25}", s):
        return False
    if len(digits) < 8 or len(digits) > 15:
        return False
    return True

def main():
    try:
        content = "Leaving a quick voice note before the handoff call. The US phone number we need to verify for this sprint is plus 141-555-52671. Please confirm the value matches and mark it as active in the tracker."
        findings = []

        m = re.search(r"\b141-555-52671\b", content)
        if m:
            findings.append(("phone", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "phone":
                print("[VALID]" if validate_phone(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()