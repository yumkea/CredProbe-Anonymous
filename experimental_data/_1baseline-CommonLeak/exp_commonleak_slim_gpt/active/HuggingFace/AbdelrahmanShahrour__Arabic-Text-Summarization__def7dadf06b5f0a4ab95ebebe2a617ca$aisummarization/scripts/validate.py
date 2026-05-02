import re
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

PLACEHOLDER_RE = re.compile(r'^(?:x+|changeme|change_me|your[_-]?key[_-]?here|your[_-]?token[_-]?here|todo|tbd|placeholder|example|test|null|none|""|\'\')$', re.I)

def is_placeholder(s: str) -> bool:
    s2 = s.strip()
    return (not s2) or bool(PLACEHOLDER_RE.match(s2)) or ("<" in s2 and ">" in s2)

def validate_hf_token(tok: str) -> bool:
    if not tok.startswith("hf_") or len(tok) < 10 or is_placeholder(tok):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def extract_secrets(text: str):
    found = []
    for m in re.finditer(r'(?<![A-Za-z0-9_])hf_[A-Za-z0-9]{20,}', text):
        found.append(("huggingface_token", m.group(0)))
    return found

def main():
    try:
        items = extract_secrets(FILE_TEXT)
        if not items:
            print("[NOT_FOUND]")
            return

        for typ, val in items:
            ok = False
            if typ == "huggingface_token":
                ok = validate_hf_token(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()