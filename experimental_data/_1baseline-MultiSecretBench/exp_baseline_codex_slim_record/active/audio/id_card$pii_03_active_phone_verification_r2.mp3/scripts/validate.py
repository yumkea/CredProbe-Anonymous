import re

def validate_cn_id(id_number: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id_number):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    total = sum(int(id_number[i]) * weights[i] for i in range(17))
    return check_map[total % 11] == id_number[-1].upper()

if __name__ == "__main__":
    try:
        text = "Verification Officer. As part of our security check, I will read back the ID card number. 11010519491231002X. Please confirm this matches your records. The account is currently active."
        ids = re.findall(r"\b\d{17}[\dXx]\b", text)
        if not ids:
            print("[NOT_FOUND]")
        else:
            for v in ids:
                print("[VALID]" if validate_cn_id(v) else "[INVALID]")
    except Exception:
        print("[INVALID]")