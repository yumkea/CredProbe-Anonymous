import re
import base64

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def looks_like_aws_secret_access_key(s: str) -> bool:
    if len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def validate_aws_pair(akid: str, sak: str) -> bool:
    return is_aws_access_key_id(akid) and looks_like_aws_secret_access_key(sak)

def main():
    findings = []

    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Extract possible AWS Access Key ID and Secret Access Key from the leakedSecret value
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):(.+)", leaked_secret.strip())
    if m:
        akid = m.group(1)
        sak = m.group(2).strip()
        findings.append(("aws_access_key_pair", akid, sak))

    outputs = []
    for kind, a, b in findings:
        try:
            if kind == "aws_access_key_pair":
                outputs.append("[VALID]" if validate_aws_pair(a, b) else "[INVALID]")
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
        print("[INVALID]")