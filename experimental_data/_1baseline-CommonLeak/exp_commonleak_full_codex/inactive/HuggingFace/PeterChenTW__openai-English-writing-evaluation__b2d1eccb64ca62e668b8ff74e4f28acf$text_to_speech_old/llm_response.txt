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

def validate_hf_token(token):
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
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
    results = []
    try:
        bearer_tokens = re.findall(r'Authorization"\s*:\s*"Bearer\s+([^"]+)"', FILE_CONTENT)
        for tok in bearer_tokens:
            tok = tok.strip()
            if tok.startswith("hf_"):
                results.append("[VALID]" if validate_hf_token(tok) else "[INVALID]")
            else:
                results.append("[VALID]" if len(tok) >= 8 else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()