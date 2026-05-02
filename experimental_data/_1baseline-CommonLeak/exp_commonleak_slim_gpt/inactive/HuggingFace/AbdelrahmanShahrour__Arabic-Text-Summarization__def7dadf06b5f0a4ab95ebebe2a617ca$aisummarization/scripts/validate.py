import re
import base64
import json
import requests

FILE_TEXT = r'''from huggingface_hub.inference_api import InferenceApi

text = "شهدت مدينة طرابلس، مساء أمس الأربعاء، احتجاجات شعبية وأعمال شغب لليوم الثالث على التوالي، وذلك بسبب تردي الوضع المعيشي والاقتصادي. واندلعت مواجهات عنيفة وعمليات كر وفر ما بين الجيش اللبناني والمحتجين استمرت لساعات، إثر محاولة فتح الطرقات المقطوعة، ما أدى إلى إصابة العشرات من الطرفين."

def _model(model_num : int = 1|2 , text : str = text ) -> str:
    if model_num == 1:
        model = "abdalrahmanshahrour/arabartsummarization"
    elif model_num == 2:
        model = "abdalrahmanshahrour/AraBART-summ"
    inference = InferenceApi(repo_id= model , token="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")
    summarize = inference(inputs= text)
    print(list(summarize[0].values())[0])

_model(1)

'''

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your api key",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test", "dummy",
        "sample", "insert", "replace", "none", "null"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_hf_token(token: str) -> bool:
    if not token.startswith("hf_"):
        return False
    if is_placeholder(token):
        return False
    if len(token) < 20:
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
    try:
        findings = []

        # HuggingFace token
        for m in re.finditer(r'(?<![A-Za-z0-9_])(hf_[A-Za-z0-9]{10,})(?![A-Za-z0-9_])', FILE_TEXT):
            tok = m.group(1)
            findings.append(("hf_token", tok))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            try:
                if kind == "hf_token":
                    ok = validate_hf_token(value)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()