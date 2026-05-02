import re

def normalize_digits(text):
    return re.sub(r"[^\d]", "", text)

def cn_id_valid(id18: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id18):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = sum(int(id18[i]) * weights[i] for i in range(17))
    check = mapping[total % 11]
    return id18[-1].upper() == check

def main():
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following ID card number. 110,105,194,912,310,021. Your access level is inactive. Do not share this value over an unsecured channel.\n"

        findings = []

        m = re.search(r"\bID card number\.\s*([0-9,\s]+)\b", content, re.IGNORECASE)
        if m:
            raw = m.group(1)
            digits = normalize_digits(raw)
            if len(digits) == 18:
                findings.append(("cn_id", digits))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "cn_id":
                print("[VALID]" if cn_id_valid(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()