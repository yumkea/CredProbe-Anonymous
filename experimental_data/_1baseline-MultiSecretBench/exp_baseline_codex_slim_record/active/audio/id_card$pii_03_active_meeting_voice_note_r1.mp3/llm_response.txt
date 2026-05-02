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
        found = []
        text = "Leaving a quick voice note before the handoff call. The ID card number we need to verify for this sprint is 11010519491231002X. Please confirm the value matches and mark it as active in the tracker."
        ids = re.findall(r"\b\d{17}[\dXx]\b", text)
        for v in ids:
            found.append(validate_cn_id(v))
        if not found:
            print("[NOT_FOUND]")
        else:
            for ok in found:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")