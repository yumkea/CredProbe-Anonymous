import re

def normalize_digits(text: str) -> str:
    return re.sub(r"[^\d]", "", text)

def china_id_check(id18: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id18):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    s = 0
    for i in range(17):
        s += int(id18[i]) * weights[i]
    expected = check_map[s % 11]
    return id18[-1].upper() == expected

def main():
    try:
        text = (
            "Verification Officer. As part of our security check, I will read back the ID card number. "
            "110,105,194,912,310,021. Please confirm this matches your records. The account is currently inactive."
        )

        found_any = False
        outputs = []

        # Detect China 18-digit ID number possibly separated by punctuation/spaces
        # Here, it's clearly a sequence of digits separated by commas that forms 18 digits.
        digits = normalize_digits(text)
        if len(digits) >= 18:
            # Prefer exact 18-digit sequences if present
            candidates = set(re.findall(r"\d{17}[\dXx]", text))
            if not candidates:
                # Try to recover comma-separated form: look for "ID card number" then nearby digits
                m = re.search(r"ID card number[^0-9Xx]*([0-9Xx,\s\-]{18,})", text, re.IGNORECASE)
                if m:
                    cand = normalize_digits(m.group(1))
                    if len(cand) >= 18:
                        candidates.add(cand[:18])

            for cand in candidates:
                found_any = True
                outputs.append("[VALID]" if china_id_check(cand) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; output INVALID for any unexpected error
        print("[INVALID]")

if __name__ == "__main__":
    main()