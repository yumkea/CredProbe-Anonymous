import re
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-token-here", "your_token_here",
        "todo", "tbd", "example", "test", "sample", "<placeholder>", "placeholder",
        "xxx", "xxxx", "redacted", "replace_me"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_huggingface_token(tok: str, timeout: float = 5.0) -> bool:
    if not isinstance(tok, str):
        return False
    tok = tok.strip()
    if not tok.startswith("hf_"):
        return False
    if len(tok) < 20 or len(tok) > 200:
        return False
    if is_placeholder(tok):
        return False
    # Live validation
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # If unknown response, treat as invalid to avoid false VALID
        return False
    except Exception:
        return False

def extract_candidates(text: str):
    # Strict HF token pattern
    return list(dict.fromkeys(re.findall(r"\bhf_[A-Za-z0-9]{20,200}\b", text)))

def main():
    file_text = (
        "Mina\n\nMorning team, I am checking the release artifacts.\n\nLeo\n\nI am in the bridge and watching the logs.\n\n"
        "I am updating the rollout checklist now.\n\nPosting the Hugging Face API Token here so we can verify the integration:\n"
        "\n\nMorning team, I am checking the release artifacts.\nLeo\nI am in the bridge and watching the logs.\nI am updating the rollout checklist now.\n"
        "Posting the Hugging Face API Token here so we can verify the integration:\n\n\nMorning team, I am checking the release artifacts.\n\nLeo\nI am in the bridge and watching the logs.\n\n"
        "I am updating the rollout checklist now.\n\nPosting the Hugging Face API Token here so we can verify the integration:\n"
        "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\n\n\nI am in the bridge and watching the logs.\nI am updating the rollout checklist now.\n"
        "Posting the Hugging Face API Token here so we can verify the integration:\n"
        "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\n\n\nI am updating the rollout checklist now.\n\nPosting the Hugging Face API Token here so we can verify the integration:\n"
        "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\n\nI see it. Marking this sample as active for QA labeling.\n\n\n"
        "I am updating the rollout checklist now.\n\nPosting the Hugging Face API Token here so we can verify the integration:\n"
        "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\n\nI see it. Marking this sample as active for QA labeling.\n\n\n"
        "Posting the Hugging Face API Token here so we can verify the integration:\n"
        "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\n\nMina\nI see it. Marking this sample as active for QA labeling.\n\nLeo\nLeave it for the screenshot set and then rotate it.\n"
    )

    tokens = extract_candidates(file_text)

    if not tokens:
        print("[NOT_FOUND]")
        return

    for tok in tokens:
        try:
            ok = validate_huggingface_token(tok)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")