import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "placeholder", "dummy", "sample"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_openai_key(key):
    if not key or is_placeholder(key):
        return False
    if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", key):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        content = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: OpenAI API Key
Status Label: inactive
Exact Credential: sk-proj-URJNlnxXyXbA_OZGF-5OwycSYNsD_oQRqiWgDO-NfzX2f9-qNKgotCXoQX
xz9yhlREnK9tcAryT3BlbkFJqGRMIcwfOamzYTKALGlcCdyCtv_ytIbQ1FrPfpkPtzm_Qv0pm5kfhWX4-r
GruD9Vv_T4rMCz8B
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation."""
        lines = content.splitlines()
        key = None
        for i, line in enumerate(lines):
            if "Exact Credential:" in line:
                part = line.split("Exact Credential:", 1)[1].strip()
                if part:
                    chunks = [part]
                    j = i + 1
                    while j < len(lines):
                        nxt = lines[j].strip()
                        if not nxt:
                            break
                        if re.match(r"^[A-Za-z][A-Za-z ]+(:)?$", nxt):
                            break
                        if re.search(r"\s", nxt):
                            break
                        chunks.append(nxt)
                        j += 1
                    candidate = "".join(chunks)
                    if candidate.startswith("sk-"):
                        key = candidate
                        break

        if not key:
            m = re.search(r"\bsk-[A-Za-z0-9_\-]{20,}\b", content)
            if m:
                key = m.group(0)

        if not key:
            print("[NOT_FOUND]")
            return

        print("[VALID]" if validate_openai_key(key) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()