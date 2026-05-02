import re
import base64

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "null", "none"
    ]
    return v in placeholders or all(ch == "x" for ch in v)

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    # AWS secret access keys are typically base64-ish: A-Z a-z 0-9 / + =
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak))

def main():
    findings = []

    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    if leaked_secret and ":" in leaked_secret:
        akid, sak = leaked_secret.split(":", 1)
        akid = akid.strip()
        sak = sak.strip()

        # Validate AKID
        try:
            if is_placeholder(akid):
                findings.append(False)
            else:
                findings.append(validate_aws_access_key_id(akid))
        except Exception:
            findings.append(False)

        # Validate SAK
        try:
            if is_placeholder(sak):
                findings.append(False)
            else:
                findings.append(validate_aws_secret_access_key(sak))
        except Exception:
            findings.append(False)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid output line(s) but ensure exit code 0
        print("[INVALID]")