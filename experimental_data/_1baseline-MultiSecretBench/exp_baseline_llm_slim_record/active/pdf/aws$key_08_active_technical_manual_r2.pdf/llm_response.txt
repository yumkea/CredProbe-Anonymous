import re
import base64
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your token", "your_token", "todo", "tbd", "xxx", "example", "<placeholder>",
        "placeholder", "test", "sample", "dummy"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 40:
            return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
    except Exception:
        pass
    return True

def validate_openai_key_live(token: str) -> bool:
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    labels = []

    # Embedded from provided file content
    snapshot = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
    if snapshot and not is_placeholder(snapshot):
        if ":" in snapshot:
            akid, rest = snapshot.split(":", 1)
            akid_ok = validate_aws_access_key_id(akid)
            sak_ok = validate_aws_secret_access_key(rest)
            labels.append("[VALID]" if akid_ok else "[INVALID]")
            labels.append("[VALID]" if sak_ok else "[INVALID]")
        else:
            labels.append("[VALID]" if validate_aws_access_key_id(snapshot) else "[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid result line
        print("[INVALID]")