import re

def is_e164_phone(s: str) -> bool:
    # E.164: + followed by 8-15 digits (some systems allow 7; keep lenient but sane)
    return bool(re.fullmatch(r"\+[1-9]\d{7,14}", s))

def main():
    try:
        text = "Support agent, could you please confirm your US phone number for account verification? The value we have on record is plus 11115552671. Is that correct?"
        # Extract phone written as "plus 11115552671" -> "+11115552671"
        m = re.search(r"\bplus\s+([0-9]{8,15})\b", text, flags=re.IGNORECASE)
        findings = []
        if m:
            phone = "+" + m.group(1)
            findings.append(("phone", phone))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, val in findings:
            print("[VALID]" if is_e164_phone(val) else "[INVALID]")
    except Exception:
        # Must not crash; treat unexpected errors as invalid finding
        print("[INVALID]")

if __name__ == "__main__":
    main()