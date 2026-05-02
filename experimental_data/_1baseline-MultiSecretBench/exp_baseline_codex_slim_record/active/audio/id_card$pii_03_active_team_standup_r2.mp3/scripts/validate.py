import re

def validate_cn_id(id_number: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id_number):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    total = sum(int(id_number[i]) * weights[i] for i in range(17))
    check = mapping[total % 11]
    return id_number[-1].upper() == check

def main():
    try:
        text = "Yesterday I validated the ID card number for staging. The value is 11010519491231002X. Which the system has flagged as active. Rotation is scheduled for end of sprint."
        matches = re.findall(r"\b\d{17}[\dXx]\b", text)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in matches:
            if validate_cn_id(m):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()