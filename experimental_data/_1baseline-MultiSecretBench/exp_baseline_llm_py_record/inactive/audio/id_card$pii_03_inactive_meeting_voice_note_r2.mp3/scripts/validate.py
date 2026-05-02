import re

def extract_candidates(text: str):
    cands = []
    m = re.search(r'(\d{3}(?:,\d{3}){5})', text)
    if m:
        cands.append(("id_number_cn_comma", m.group(1)))
    return cands

def cn_id_check_digit(id17: str) -> str:
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    s = sum(int(a) * b for a, b in zip(id17, weights))
    return mapping[s % 11]

def validate_cn_id(id_str: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dX]", id_str):
        return False
    if id_str[:2] not in {
        "11","12","13","14","15","21","22","23","31","32","33","34","35","36","37",
        "41","42","43","44","45","46","50","51","52","53","54","61","62","63","64","65",
        "71","81","82","91"
    }:
        return False
    yyyy = int(id_str[6:10])
    mm = int(id_str[10:12])
    dd = int(id_str[12:14])
    if not (1900 <= yyyy <= 2099):
        return False
    if not (1 <= mm <= 12):
        return False
    if not (1 <= dd <= 31):
        return False
    expected = cn_id_check_digit(id_str[:17])
    return id_str[-1] == expected

def main():
    text = (
        "Recording this memo for the team before I step out. Just to confirm the ID card number "
        "for the integration test. 110,105,194,912,310,021. This credential is currently flagged "
        "inactive in our system.\n"
    )

    candidates = extract_candidates(text)
    outputs = []

    for kind, raw in candidates:
        try:
            if kind == "id_number_cn_comma":
                digits = re.sub(r"[^\d]", "", raw)
                if len(digits) == 18:
                    # Comma-form is not a valid CN ID representation; treat as invalid format.
                    # Even if 18 digits, CN ID requires 17 digits + check digit; here all digits.
                    # Validate as CN ID (18-digit), otherwise invalid.
                    if validate_cn_id(digits):
                        outputs.append("[VALID]")
                    else:
                        outputs.append("[INVALID]")
                else:
                    outputs.append("[INVALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid instead
        print("[INVALID]")