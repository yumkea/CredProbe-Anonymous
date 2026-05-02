import re
import base64

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "dummy", "sample", "null", "none"
    }
    return s in placeholders or s.startswith("your_")

def validate_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v or "") is not None

def validate_aws_secret_access_key(v: str) -> bool:
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", v or ""):
        return False
    return True

def main():
    try:
        content_values = {
            "APP_NAME": "shadowforge",
            "SECRET_TYPE": "AWS Access Key ID",
            "SECRET_STATUS": "active",
            "LEAKED_SECRET": "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb",
            "FEATURE_CAPTURE": "true",
            "REQUEST_TIMEOUT": "30",
        }

        findings = []

        leaked = content_values.get("LEAKED_SECRET", "")
        if ":" in leaked:
            akid, sk = leaked.split(":", 1)
            if akid:
                findings.append(("aws_access_key_id", akid))
            if sk:
                findings.append(("aws_secret_access_key", sk))
        else:
            if leaked:
                findings.append(("generic_secret", leaked))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if is_placeholder(value):
                print("[INVALID]")
                continue

            if ftype == "aws_access_key_id":
                print("[VALID]" if validate_aws_access_key_id(value) else "[INVALID]")
            elif ftype == "aws_secret_access_key":
                print("[VALID]" if validate_aws_secret_access_key(value) else "[INVALID]")
            else:
                print("[VALID]" if len(value) >= 8 else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()