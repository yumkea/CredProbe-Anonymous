import re

def is_cn_id_18(idnum: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idnum):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    s = sum(int(idnum[i]) * weights[i] for i in range(17))
    return check_map[s % 11] == idnum[-1].upper()

def main():
    try:
        text = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following ID card number. 110,105,194,912,310,021. Your access level is inactive. Do not share this value over an unsecured channel."
        findings = []

        m = re.search(r'ID card number\.\s*([0-9,\s]+)\.', text, re.IGNORECASE)
        if m:
            raw = m.group(1)
            candidate = re.sub(r'[^0-9Xx]', '', raw)
            if candidate:
                findings.append(("id_number", candidate))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "id_number":
                print("[VALID]" if is_cn_id_18(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()