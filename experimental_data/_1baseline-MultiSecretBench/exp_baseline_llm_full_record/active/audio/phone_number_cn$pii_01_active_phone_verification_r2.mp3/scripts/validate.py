import re

def is_valid_cn_mobile_with_country(s: str) -> bool:
    t = re.sub(r"[\s\-()]", "", s)
    if t.startswith("+86"):
        t = t[3:]
    return bool(re.fullmatch(r"1[3-9]\d{9}", t))

def main():
    findings = []
    text = "Verification Officer. As part of our security check, I will read back the China phone number. Plus 86-13812345678. Please confirm this matches your records. The account is currently active.\n"

    m = re.search(r"\b(?:\+?\s*86[\s\-]*)?(1[3-9]\d{9})\b", text)
    if m:
        phone = m.group(0)
        findings.append(("phone", phone))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "phone":
                print("[VALID]" if is_valid_cn_mobile_with_country(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")