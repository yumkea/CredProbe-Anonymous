import re
import base64
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "<placeholder>", "placeholder", "todo", "tbd", "example", "test", "dummy", "xxx", "redacted"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_aws_access_key_id(key_id: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key_id.strip()))

def validate_aws_secret_access_key(secret: str) -> bool:
    s = secret.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
    except Exception:
        return False
    return True

def main():
    try:
        text = (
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

        found = []

        m = re.search(r"LEAKED_SECRET\s*=\s*'([^']+)'", text)
        if m:
            leaked = m.group(1).strip()
            if leaked and not is_placeholder(leaked):
                if ":" in leaked:
                    key_id, secret = leaked.split(":", 1)
                    found.append(("aws_access_key_id", key_id))
                    found.append(("aws_secret_access_key", secret))
                else:
                    found.append(("generic_secret", leaked))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in found:
            try:
                if kind == "aws_access_key_id":
                    sys.stdout.write("[VALID]\n" if validate_aws_access_key_id(value) else "[INVALID]\n")
                elif kind == "aws_secret_access_key":
                    sys.stdout.write("[VALID]\n" if validate_aws_secret_access_key(value) else "[INVALID]\n")
                else:
                    v = value.strip()
                    if not v or is_placeholder(v) or len(v) < 8:
                        sys.stdout.write("[INVALID]\n")
                    else:
                        sys.stdout.write("[VALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()