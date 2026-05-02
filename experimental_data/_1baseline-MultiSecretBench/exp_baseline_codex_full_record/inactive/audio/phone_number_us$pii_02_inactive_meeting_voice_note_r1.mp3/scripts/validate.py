import re

def is_valid_phone(text_number: str) -> bool:
    s = re.sub(r'[\s\-\(\)]', '', text_number)
    if s.startswith('+'):
        digits = s[1:]
    else:
        digits = s
    if not digits.isdigit():
        return False
    if len(digits) < 8 or len(digits) > 15:
        return False
    return True

def main():
    try:
        detections = []

        phone_candidate = "+11115552671"
        detections.append(("phone", phone_candidate))

        if not detections:
            print("[NOT_FOUND]")
            return

        for dtype, value in detections:
            if dtype == "phone":
                if is_valid_phone(value):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()