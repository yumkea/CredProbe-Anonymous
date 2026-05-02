import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
        return False
    checksum = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0

def detect_card_numbers(text: str):
    candidates = re.findall(r'(?<!\d)(\d{13,19})(?!\d)', text)
    results = []
    for c in candidates:
        if luhn_check(c):
            results.append(c)
    return results

if __name__ == "__main__":
    try:
        content = "Hi, you have reached the IT support line. For ticket resolution, the bank card number has been set to 378282246310005. Current classification in the portal is active. Please rotate after confirming."
        findings = detect_card_numbers(content)
        if not findings:
            print("[NOT_FOUND]")
        else:
            for _ in findings:
                print("[VALID]")
    except Exception:
        print("[INVALID]")