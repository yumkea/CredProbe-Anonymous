import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    s_strip = s.strip().lower()
    placeholders = [
        "xxx", "xxxxx", "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "<placeholder>", "placeholder", "todo", "example", "test", "sample", "dummy", "null", "none"
    ]
    if s_strip in placeholders:
        return True
    if "your_" in s_strip and "key" in s_strip:
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret access keys are 40 chars from base64-ish charset: [A-Za-z0-9/+=]
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    # Not required, but lightly sanity check decodability
    try:
        # Many secrets won't be valid base64 due to length not multiple of 4; allow padding if needed
        padded = sak + "=" * ((4 - (len(sak) % 4)) % 4)
        base64.b64decode(padded, validate=False)
    except Exception:
        pass
    return True

def main():
    try:
        text = """以下是校正后的完整文字内容：

```
Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
```
"""
        found_any = False
        outputs = []

        # Detect "AKIA..." optionally followed by ":" and a 40-char AWS Secret Access Key
        # Keep detection scoped to likely AWS credential patterns to avoid false positives.
        aws_pair_re = re.compile(r"\b(AKIA[0-9A-Z]{16})\b(?:\s*[:=]\s*([A-Za-z0-9/+=]{40}))?")
        for m in aws_pair_re.finditer(text):
            akid = m.group(1)
            sak = m.group(2)

            # Validate Access Key ID
            found_any = True
            if is_placeholder(akid):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")

            # Validate Secret Access Key if present
            if sak is not None:
                found_any = True
                if is_placeholder(sak):
                    outputs.append("[INVALID]")
                else:
                    outputs.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)

    except Exception:
        # Must not crash; print INVALID and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)