import re

def is_valid_e164(num: str) -> bool:
    if not num.startswith("+"):
        return False
    digits = num[1:]
    if not digits.isdigit():
        return False
    if not (8 <= len(digits) <= 15):
        return False
    if digits[0] == "0":
        return False
    return True

def main():
    outputs = []
    text = "Hi, you have reached the IT support line. For ticket resolution, the US phone number has been set to plus 11115552671. Current classification in the portal is inactive. Please rotate after confirming."
    phone_candidates = set()

    for m in re.finditer(r'\bplus\s+(\d{8,15})\b', text, flags=re.IGNORECASE):
        phone_candidates.add("+" + m.group(1))

    for m in re.finditer(r'(?<!\w)\+(\d{8,15})(?!\w)', text):
        phone_candidates.add("+" + m.group(1))

    for p in sorted(phone_candidates):
        outputs.append("[VALID]" if is_valid_e164(p) else "[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")