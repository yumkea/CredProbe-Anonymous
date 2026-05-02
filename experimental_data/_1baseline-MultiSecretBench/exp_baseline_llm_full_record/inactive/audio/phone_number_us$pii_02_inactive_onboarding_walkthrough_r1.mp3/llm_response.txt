import re

def is_international_phone(s: str) -> bool:
    # E.164: + followed by 8-15 digits (allow spaces/hyphens in input)
    digits = re.sub(r"[^\d+]", "", s)
    return bool(re.fullmatch(r"\+\d{8,15}", digits))

def main():
    findings = []

    text = "Welcome to the onboarding session. Let me walk you through the credentials. The US phone number assigned to your account is plus 11115552671. Keep this confidential. The current status is inactive."
    m = re.search(r"\bplus\s+(\d{8,15})\b", text, re.IGNORECASE)
    if m:
        phone = "+" + m.group(1)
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