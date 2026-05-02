import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    findings = []

    access_key_example = "AKIA6JPIPW7QDHGGKQWU"
    secret_in_combined_example = "188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    secret_key_example = "EKfx3wOWWiGk1WgBTAZfF/2dq3SbDsQj4jdyOMOv"

    findings.append("[VALID]" if is_aws_access_key_id(access_key_example) else "[INVALID]")
    findings.append("[VALID]" if is_aws_secret_access_key(secret_in_combined_example) else "[INVALID]")
    findings.append("[VALID]" if is_aws_secret_access_key(secret_key_example) else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            print(f)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")