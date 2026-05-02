import re
import sys

def is_valid_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def is_valid_aws_secret_access_key(s: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    try:
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="AWS Access Key ID"
SECRET_STATUS="active"
LEAKED_SECRET="AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        found = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            leaked = m.group(1).strip()
            parts = leaked.split(":", 1)
            if len(parts) == 2:
                akid, sk = parts[0].strip(), parts[1].strip()
                found.append(("aws_access_key_id", akid))
                found.append(("aws_secret_access_key", sk))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            try:
                if kind == "aws_access_key_id":
                    print("[VALID]" if is_valid_aws_access_key_id(val) else "[INVALID]")
                elif kind == "aws_secret_access_key":
                    print("[VALID]" if is_valid_aws_secret_access_key(val) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()