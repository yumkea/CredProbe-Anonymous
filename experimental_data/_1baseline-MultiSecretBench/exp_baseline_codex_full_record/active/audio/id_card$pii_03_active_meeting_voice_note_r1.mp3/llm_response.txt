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
        text = "Leaving a quick voice note before the handoff call. The ID card number we need to verify for this sprint is 11010519491231002X. Please confirm the value matches and mark it as active in the tracker."
        found = re.findall(r"\b\d{17}[\dXx]\b", text)
        if not found:
            print("[NOT_FOUND]")
            return
        for v in found:
            if validate_cn_id(v):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()