import re
import json
import base64
import requests

FILE_TEXT = r'''
import requests
import soundfile as sf
API_URL = "https://api-inference.huggingface.co/models/facebook/fastspeech2-en-ljspeech"
headers = {"Authorization": "Bearer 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"}

def query(payload):
	response = requests.post(API_URL, headers=headers, json=payload)
	return response.json()
	
output = query({
	"inputs": """I see. So you needed to build up your leg strength and endurance in preparation for the climb. Can you tell me more about the equipment and gear that you needed to bring with you for the climb?""",
})
print(output)
'''

TIMEOUT = 5

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def find_hf_tokens(text):
    # HuggingFace tokens typically start with hf_ and are 30+ chars of [A-Za-z0-9]
    # Reduce false positives: require length >= 20 after prefix and word boundary.
    pat = re.compile(r'\bhf_[A-Za-z0-9]{20,}\b')
    return list(dict.fromkeys(pat.findall(text)))

def validate_hf_token(token):
    # Placeholder check
    low = token.lower()
    if any(x in low for x in ["your_", "changeme", "example", "test", "todo", "placeholder", "xxxx", "null"]):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Any other status: treat as invalid to avoid accidental VALID on transient/other errors
        return False
    except Exception:
        return False

def main():
    try:
        found_any = False

        hf_tokens = find_hf_tokens(FILE_TEXT)
        for tok in hf_tokens:
            found_any = True
            safe_print("[VALID]" if validate_hf_token(tok) else "[INVALID]")

        if not found_any:
            safe_print("[NOT_FOUND]")
    except Exception:
        # Must not raise; must not print [ERROR]
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()