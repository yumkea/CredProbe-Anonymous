import re

def validate_cn_id(id_number: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id_number):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    total = sum(int(id_number[i]) * weights[i] for i in range(17))
    expected = check_map[total % 11]
    return id_number[-1].upper() == expected

if __name__ == "__main__":
    try:
        text = "Quick update on the credential rotation task. The ID card number under review is 11010519491231002X. Marking it active and moving to the next item."
        ids = re.findall(r"\b\d{17}[\dXx]\b", text)
        if not ids:
            print("[NOT_FOUND]")
        else:
            for v in ids:
                if validate_cn_id(v):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")