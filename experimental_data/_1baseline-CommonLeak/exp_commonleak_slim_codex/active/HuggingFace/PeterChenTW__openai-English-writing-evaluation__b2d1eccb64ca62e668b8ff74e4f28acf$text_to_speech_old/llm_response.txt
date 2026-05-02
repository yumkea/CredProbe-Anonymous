import re
import requests

FILE_CONTENT = r'''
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

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "null", "none"
    }
    return s in placeholders or "your_" in s or "example" in s

def validate_hf_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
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
    results = []
    try:
        # Detect HuggingFace tokens
        tokens = re.findall(r"\bhf_[A-Za-z0-9]{20,}\b", FILE_CONTENT)
        for t in tokens:
            results.append("[VALID]" if validate_hf_token(t) else "[INVALID]")

        # Detect bearer tokens in headers
        bearer_matches = re.findall(r"Authorization\"\s*:\s*\"Bearer\s+([^\"]+)\"", FILE_CONTENT)
        for bt in bearer_matches:
            if bt.startswith("hf_"):
                # already validated above, avoid duplicate output for same token
                if bt not in tokens:
                    results.append("[VALID]" if validate_hf_token(bt) else "[INVALID]")
            else:
                results.append("[VALID]" if (not is_placeholder(bt) and len(bt.strip()) >= 8) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()