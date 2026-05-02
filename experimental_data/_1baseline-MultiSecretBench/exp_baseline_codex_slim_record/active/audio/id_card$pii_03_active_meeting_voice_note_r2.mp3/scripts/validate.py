import re

def is_cn_id_valid(id_number: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id_number):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    total = sum(int(id_number[i]) * weights[i] for i in range(17))
    expected = check_map[total % 11]
    return id_number[-1].upper() == expected

def main():
    try:
        text = "Recording this memo for the team before I step out. Just to confirm the ID card number for the integration test. 11010519491231002X. This credential is currently flagged active in our system."
        matches = re.findall(r"\b\d{17}[\dXx]\b", text)
        found = False
        for m in matches:
            found = True
            if is_cn_id_valid(m):
                print("[VALID]")
            else:
                print("[INVALID]")
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()