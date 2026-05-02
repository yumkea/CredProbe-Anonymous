import re

def is_valid_cn_id(id_num: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id_num):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    total = sum(int(id_num[i]) * weights[i] for i in range(17))
    check_digit = check_map[total % 11]
    return id_num[-1].upper() == check_digit

def main():
    try:
        text = "Welcome to the onboarding session. Let me walk you through the credentials. The ID card number assigned to your account is 11010519491231002X. Keep this confidential. The current status is active."
        found = re.findall(r"\b\d{17}[\dXx]\b", text)
        if not found:
            print("[NOT_FOUND]")
            return
        for v in found:
            if is_valid_cn_id(v):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()