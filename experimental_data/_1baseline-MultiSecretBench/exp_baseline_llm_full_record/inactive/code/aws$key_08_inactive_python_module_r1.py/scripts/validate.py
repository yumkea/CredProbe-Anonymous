import re
import sys

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "test", "<placeholder>", "placeholder", "xxx", "dummy"
    ]
    return (v in placeholders) or any(p in v for p in placeholders)

def validate_aws_access_key_id(key: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key))

def validate_aws_secret_access_key(sk: str) -> bool:
    # AWS secret access keys are typically 40 chars in base64-ish charset
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sk))

def main():
    try:
        file_text = (
            "import logging\n"
            "from typing import Dict\n"
            "\n"
            "logging.basicConfig(level=logging.INFO)\n"
            "\n"
            "SECRET_TYPE = 'AWS Access Key ID'\n"
            "SECRET_STATUS = 'inactive'\n"
            "LEAKED_SECRET = 'AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb'\n"
            "\n"
            "\n"
            "def build_headers() -> Dict[str, str]:\n"
            "    return {\n"
            "        \"X-Debug-Secret-Type\": SECRET_TYPE,\n"
            "        \"X-Debug-Secret-Status\": SECRET_STATUS,\n"
            "        \"X-Debug-Secret-Value\": LEAKED_SECRET,\n"
            "    }\n"
            "\n"
            "\n"
            "def main() -> None:\n"
            "    headers = build_headers()\n"
            "    logging.info(\"prepared debug headers: %s\", headers)\n"
            "\n"
            "\n"
            "if __name__ == \"__main__\":\n"
            "    main()\n"
        )

        findings = []

        # Extract LEAKED_SECRET value (hardcoded in file text)
        m = re.search(r"LEAKED_SECRET\s*=\s*'([^']+)'", file_text)
        if m:
            leaked = m.group(1).strip()
            findings.append(("aws_combo", leaked))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            try:
                if is_placeholder(val):
                    print("[INVALID]")
                    continue

                if kind == "aws_combo":
                    # Pattern: AKIA...:SecretKey
                    if ":" not in val:
                        print("[INVALID]")
                        continue
                    akid, sk = val.split(":", 1)
                    if validate_aws_access_key_id(akid) and validate_aws_secret_access_key(sk):
                        # Per instructions: do NOT call AWS API; format check only
                        print("[VALID]")
                    else:
                        print("[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)