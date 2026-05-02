import re

def normalize_id_candidate(text):
    digits = re.findall(r'\d', text)
    if len(digits) == 18:
        return ''.join(digits)
    return None

def validate_cn_id(id_number):
    if not re.fullmatch(r'\d{17}[\dXx]', id_number):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
    total = sum(int(id_number[i]) * weights[i] for i in range(17))
    expected = check_map[total % 11]
    return id_number[-1].upper() == expected

if __name__ == "__main__":
    try:
        content = "Recording this memo for the team before I step out. Just to confirm the ID card number for the integration test. 110,105,194,912,310,021. This credential is currently flagged inactive in our system."
        id_candidate = normalize_id_candidate(content)
        if id_candidate:
            if validate_cn_id(id_candidate):
                print("[VALID]")
            else:
                print("[INVALID]")
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")