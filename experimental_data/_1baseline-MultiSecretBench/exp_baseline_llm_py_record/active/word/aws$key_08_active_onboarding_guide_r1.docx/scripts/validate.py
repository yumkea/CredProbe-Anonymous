import re
import base64
import sys

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def is_aws_secret_access_key(s: str) -> bool:
    v = s.strip()
    if len(v) != 40:
        return False
    # AWS secret access keys are typically base64-ish with /+=
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", v))

def main():
    results = []

    # Embedded from provided file content
    embedded = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Detect AWS Access Key ID + Secret Access Key in colon-separated snapshot
    m = re.fullmatch(r"\s*(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{20,})\s*", embedded)
    if m:
        akid = m.group(1)
        secret = m.group(2)

        # Validate AKID (format check only per instructions)
        try:
            results.append("[VALID]" if is_aws_access_key_id(akid) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

        # Validate Secret Access Key (format check only; also ensure it's not placeholder-like)
        try:
            lowered = secret.strip().lower()
            placeholder = any(p in lowered for p in [
                "changeme", "change_me", "your", "todo", "example", "test", "dummy", "placeholder", "xxx"
            ]) or lowered in {"", "null", "none", "na", "n/a"}
            if placeholder:
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if is_aws_secret_access_key(secret) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding (or not found if nothing was processed)
        print("[INVALID]")
        sys.exit(0)