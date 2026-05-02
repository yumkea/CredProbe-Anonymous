import re
import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "replace_me", "dummy", "sample"
    }
    return s in placeholders or "placeholder" in s

def validate_hf_token(token: str) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
            return "[INVALID]"
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    results = []
    try:
        content = '''
from huggingface_hub.inference_api import InferenceApi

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
        tokens = re.findall(r'hf_[A-Za-z0-9]{20,}', content)
        if not tokens:
            print("[NOT_FOUND]")
        else:
            for t in tokens:
                results.append(validate_hf_token(t))
            for x in results:
                print(x)
    except Exception:
        print("[NOT_FOUND]")