import re

def is_valid_cn_phone(s: str) -> bool:
    t = re.sub(r"[ \t\r\n\-()]", "", s)
    if t.startswith("+"):
        t = t[1:]
    if t.startswith("86"):
        t = t[2:]
    return re.fullmatch(r"1[3-9]\d{9}", t) is not None

def main():
    findings = []

    text = ("This is the Environment Access Guide. Pay attention to the credential details. "
            "Please note down the following China phone number. Plus 86-13812345678. "
            "Your access level is active. Do not share this value over an unsecured channel.\n")

    m = re.search(r"\+?\s*86[\s\-]*1[3-9]\d[\s\-]*\d{4}[\s\-]*\d{4}", text)
    if m:
        phone = m.group(0)
        try:
            findings.append("[VALID]" if is_valid_cn_phone(phone) else "[INVALID]")
        except Exception:
            findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for x in findings:
            print(x)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")