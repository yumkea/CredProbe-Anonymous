import re
import base64

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "your_token_here", "todo", "tbd", "xxx", "example", "<placeholder>", "placeholder",
        "test", "dummy", "sample"
    ]
    return (s2 in placeholders) or ("your_" in s2 and "here" in s2) or s2.startswith("example")

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if is_placeholder(sak):
        return False
    # AWS secret access keys are typically base64-like: A-Z a-z 0-9 / + =
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        # Not required to be decodable, but a sanity check; ignore padding issues
        pad = "=" * ((4 - (len(sak) % 4)) % 4)
        base64.b64decode((sak + pad).encode("ascii"), validate=False)
    except Exception:
        pass
    return True

def main():
    # Extracted from file content (do not print these values)
    leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    findings = []

    m = re.fullmatch(r"(AKIA[0-9A-Z]{16})\:([^\s]+)", leaked.strip())
    if m:
        akid = m.group(1)
        sak = m.group(2)
        findings.append(("aws_akid", akid))
        findings.append(("aws_sak", sak))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "aws_akid":
                print("[VALID]" if validate_aws_access_key_id(val) else "[INVALID]")
            elif kind == "aws_sak":
                print("[VALID]" if validate_aws_secret_access_key(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; mark as invalid per requirement
        print("[INVALID]")