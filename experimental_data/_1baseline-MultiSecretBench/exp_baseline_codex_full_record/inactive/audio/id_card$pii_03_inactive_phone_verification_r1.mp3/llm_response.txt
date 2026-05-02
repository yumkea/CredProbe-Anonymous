import re

def validate_cn_id(id_number: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id_number):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    total = sum(int(id_number[i]) * weights[i] for i in range(17))
    check_char = mapping[total % 11]
    if id_number[-1].upper() != check_char:
        return False
    year = int(id_number[6:10])
    month = int(id_number[10:12])
    day = int(id_number[12:14])
    if not (1900 <= year <= 2099):
        return False
    if not (1 <= month <= 12):
        return False
    if not (1 <= day <= 31):
        return False
    return True

if __name__ == "__main__":
    try:
        findings = ["110105194912310021"]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for v in findings:
                print("[VALID]" if validate_cn_id(v) else "[INVALID]")
    except Exception:
        print("[INVALID]")