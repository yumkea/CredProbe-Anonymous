import re

def validate_cn_id(id_number: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id_number):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    total = sum(int(id_number[i]) * weights[i] for i in range(17))
    expected = check_map[total % 11]
    return id_number[-1].upper() == expected

def main():
    try:
        findings = []
        text = "Yesterday I validated the ID card number for staging. The value is 11010519491231002X. Which the system has flagged as active. Rotation is scheduled for end of sprint."
        ids = re.findall(r"\b\d{17}[\dXx]\b", text)
        for v in ids:
            findings.append("[VALID]" if validate_cn_id(v) else "[INVALID]")
        if findings:
            for f in findings:
                print(f)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()