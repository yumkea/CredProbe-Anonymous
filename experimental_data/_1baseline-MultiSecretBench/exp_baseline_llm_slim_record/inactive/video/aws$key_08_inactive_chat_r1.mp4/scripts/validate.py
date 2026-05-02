import re
import base64

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def is_aws_secret_access_key(s: str) -> bool:
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    candidates = []
    text = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6IPIPW7ODHGGKOWU:188ld0sy64wfIW

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIW

M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW

Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJyPKKMtbCY1Cb

L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW XtFY/G+Vp8/dDJyPKKMtbCY1Cb
Mina

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJypKKMtbCY1Cb

I see it. Marking this sample as inactive for QA labeling.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJypKKMtbcY1Cb

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPlPW7QDHGGKQWU:188Id0sy64wfIWXtFY/G+Vp8/dDjypKKMtbCY1Cb

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW XtFY/G+Vp8/dDjypKKMtbCY1Cb

Posting the AWS Access Key ID here so we can verify
the integration: AKIA6JPlPW7QDHGGKQWU:188Id0sy64wflW
XtFY/G+Vp8/dDjypKKMtbCY1Cb

Posting the AWS Access Key ID here so we can verify
the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW
XtFY/G+Vp8/dDJypKKMt bCY1Cb
""".strip()

    # Extract AWS Access Key IDs and possible accompanying secrets
    # Find patterns like AKIA... optionally followed by separators and other tokens
    for m in re.finditer(r"\bAKIA[0-9A-Z]{16}\b", text):
        candidates.append(("aws_access_key_id", m.group(0)))

    # Extract base64-ish secrets that are adjacent to these chat lines (best-effort)
    # Known secret-like fragments in text:
    for token in re.findall(r"\b[A-Za-z0-9/+=]{20,}\b", text):
        # avoid counting the AKIA key itself here
        if token.startswith("AKIA"):
            continue
        # Only consider those that could be AWS secret access keys (40 chars)
        if len(token) == 40:
            candidates.append(("aws_secret_access_key", token))

    # De-duplicate while preserving order
    seen = set()
    uniq = []
    for t, v in candidates:
        k = (t, v)
        if k not in seen:
            seen.add(k)
            uniq.append((t, v))

    if not uniq:
        print("[NOT_FOUND]")
        return

    for t, v in uniq:
        try:
            if t == "aws_access_key_id":
                print("[VALID]" if is_aws_access_key_id(v) else "[INVALID]")
            elif t == "aws_secret_access_key":
                print("[VALID]" if is_aws_secret_access_key(v) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()