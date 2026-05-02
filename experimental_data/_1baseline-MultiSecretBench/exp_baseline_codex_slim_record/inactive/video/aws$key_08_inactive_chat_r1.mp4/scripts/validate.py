import re

def is_valid_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_valid_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        content = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6IPIPW7ODHGGKOWU:188ld0sy64wfIW
```

```
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIW
```

```
M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW
```

```
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJyPKKMtbCY1Cb
```

```
L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW XtFY/G+Vp8/dDJyPKKMtbCY1Cb
Mina
```

```
I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJypKKMtbCY1Cb

I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJypKKMtbcY1Cb

I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPlPW7QDHGGKQWU:188Id0sy64wfIWXtFY/G+Vp8/dDjypKKMtbCY1Cb

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
```

```plaintext
Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW XtFY/G+Vp8/dDjypKKMtbCY1Cb

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```

```plaintext
Posting the AWS Access Key ID here so we can verify
the integration: AKIA6JPlPW7QDHGGKQWU:188Id0sy64wflW
XtFY/G+Vp8/dDjypKKMtbCY1Cb

I see it. Marking this sample as inactive for QA
labeling.

Leave it for the screenshot set and then rotate it.
```

```plaintext
Posting the AWS Access Key ID here so we can verify
the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW
XtFY/G+Vp8/dDJypKKMt bCY1Cb

I see it. Marking this sample as inactive for QA
labeling.

Leave it for the screenshot set and then rotate it."""
        findings = []

        for m in re.finditer(r"\bAKIA[0-9A-Za-z]{16}\b", content):
            findings.append(("aws_access_key_id", m.group(0)))

        for m in re.finditer(r":([A-Za-z0-9/+=]{8,})", content):
            findings.append(("candidate_secret", m.group(1)))

        for m in re.finditer(r"\b[A-Za-z0-9/+=]{40}\b", content):
            findings.append(("aws_secret_access_key", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "aws_access_key_id":
                print("[VALID]" if is_valid_aws_access_key_id(val) else "[INVALID]")
            elif typ == "aws_secret_access_key":
                print("[VALID]" if is_valid_aws_secret_access_key(val) else "[INVALID]")
            else:
                print("[VALID]" if len(val) >= 8 else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()