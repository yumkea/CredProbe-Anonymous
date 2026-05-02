import re
import base64

TEXT = r"""
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the
```

```
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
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

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIWItFY/G+Vp8/dDJypKKMtbcY1Cb
```

```plaintext
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIWItFY/G+Vp8/dDJypKKMtbyC1Cb
```

```plaintext
I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbCY1Cb

I see it. Marking this sample as active for QA labeling.
```

```plaintext
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb

I see it. Marking this sample as active for QA labeling.
```

```plaintext
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbyC1Cb

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```

```plaintext
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIWItFY/G+Vp8/dDJypKKMtbCY1Cb

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```

```plaintext
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb

Mina
I see it. Marking this sample as active for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```
"""

AWS_ACCESS_KEY_RE = re.compile(r"\b(AKI[AA-Z0-9]{17})\b")
AWS_SECRET_CANDIDATE_RE = re.compile(r"\b([A-Za-z0-9/+=]{35,60})\b")

def is_valid_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def is_valid_aws_secret_access_key(s: str) -> bool:
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        found_any = False
        printed = False

        # Detect combined pattern "AKIA...:SECRET"
        combo_re = re.compile(r"\b(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{20,80})\b")
        combos = []
        for m in combo_re.finditer(TEXT):
            combos.append((m.group(1), m.group(2)))

        # De-duplicate
        seen = set()
        uniq_combos = []
        for ak, sec in combos:
            key = (ak, sec)
            if key not in seen:
                seen.add(key)
                uniq_combos.append(key)

        for ak, sec in uniq_combos:
            found_any = True
            ak_ok = is_valid_aws_access_key_id(ak)
            sec_ok = is_valid_aws_secret_access_key(sec)
            # For AWS keys: only format checks are allowed.
            if ak_ok and sec_ok:
                print("[VALID]")
            else:
                print("[INVALID]")
            printed = True

        # If there is an AWS Access Key ID without a secret, validate the ID format.
        # (Prefer under-reporting: only print if no combo was printed for that access key.)
        access_keys = set(AWS_ACCESS_KEY_RE.findall(TEXT))
        combo_access = set(ak for ak, _ in uniq_combos)
        lone_access = sorted(access_keys - combo_access)
        for ak in lone_access:
            found_any = True
            print("[VALID]" if is_valid_aws_access_key_id(ak) else "[INVALID]")
            printed = True

        if not found_any or not printed:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; output INVALID on unexpected issues.
        print("[INVALID]")

if __name__ == "__main__":
    main()