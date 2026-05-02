import re

def is_valid_e164(num: str) -> bool:
    return bool(re.fullmatch(r"\+[1-9]\d{7,14}", num))

def main():
    findings = []

    text = "Hi, you have reached the IT support line. For ticket resolution, the US phone number has been set to plus 11115552671. Current classification in the portal is inactive. Please rotate after confirming.\n"

    m = re.search(r"\bplus\s+(\d{8,15})\b", text, re.IGNORECASE)
    if m:
        raw = m.group(1)
        num = "+" + raw
        findings.append(("phone", num))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "phone":
                print("[VALID]" if is_valid_e164(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()