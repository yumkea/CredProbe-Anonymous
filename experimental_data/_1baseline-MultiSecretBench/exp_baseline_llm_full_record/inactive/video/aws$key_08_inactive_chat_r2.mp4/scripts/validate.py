import re
import sys
import base64

TEXT = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
```

```
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the
```

```plaintext
Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the
```

```
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIW XtFY/G+Vp8/dDJypKKMtbcY1Cb
```

```plaintext
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIW XtFY/G+Vp8/dDjypKKMtbCY1Cb
```

```plaintext
I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wflWXtFY/G+Vp8/dDJypKKMtbcY1Cb

I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIW XtFY/G+Vp8/dDJypKKMtbCY1Cb

I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW XtFY/G+Vp8/dDjypKKMtbCY1Cb

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```

```plaintext
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJypKKMtbCY1Cb

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "yourkeyhere", "your_api_key_here", "todo",
    "example", "sample", "test", "xxx", "<placeholder>", "placeholder", "dummy"
}

def is_placeholder(s: str) -> bool:
    t = re.sub(r"[\s\"'`]+", "", (s or "")).strip().lower()
    if not t:
        return True
    if t in PLACEHOLDERS:
        return True
    if "your" in t and ("key" in t or "token" in t or "secret" in t or "password" in t):
        return True
    if "example" in t or "sample" in t:
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid or ""))

def validate_aws_secret_access_key(sak: str) -> bool:
    if not sak or is_placeholder(sak):
        return False
    s = re.sub(r"\s+", "", sak)
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s, validate=True)
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        # Detect pattern: AKIA... followed by ':' then a likely secret (may contain spaces due to transcription)
        for m in re.finditer(r"\b(AKIA[0-9A-Z]{16})\b\s*:\s*([A-Za-z0-9/+=\s]{20,80})", TEXT):
            akid = m.group(1)
            secret_raw = m.group(2)

            # Keep only likely secret chars; tolerate spaces inserted
            secret_clean = re.sub(r"[^A-Za-z0-9/+=]", "", secret_raw)

            findings.append(("aws_access_key_id", akid))
            findings.append(("aws_secret_access_key", secret_clean))

        # De-duplicate by (type,value)
        uniq = []
        seen = set()
        for t, v in findings:
            key = (t, v)
            if key not in seen and v:
                seen.add(key)
                uniq.append((t, v))
        findings = uniq

        if not findings:
            print("[NOT_FOUND]")
            return

        for t, v in findings:
            try:
                if t == "aws_access_key_id":
                    print("[VALID]" if validate_aws_access_key_id(v) else "[INVALID]")
                elif t == "aws_secret_access_key":
                    print("[VALID]" if validate_aws_secret_access_key(v) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()