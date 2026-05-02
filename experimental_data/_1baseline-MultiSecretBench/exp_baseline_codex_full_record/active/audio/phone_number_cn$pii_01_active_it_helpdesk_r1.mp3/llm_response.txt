import re

def is_valid_cn_phone(text):
    m = re.search(r'(?:(?:\+|00)\s?86[-\s]?)?(1[3-9]\d{9})\b', text)
    return m is not None

if __name__ == "__main__":
    try:
        content = "IT Help Desk. This is Alex. I am reading back the China phone number from the ticketing system. Plus 86-13812345678. Status is currently showing as active. Let me know if this needs to be updated."
        findings = []

        if re.search(r'(?:(?:\+|00)\s?86[-\s]?)?1[3-9]\d{9}\b', content):
            findings.append(is_valid_cn_phone(content))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")