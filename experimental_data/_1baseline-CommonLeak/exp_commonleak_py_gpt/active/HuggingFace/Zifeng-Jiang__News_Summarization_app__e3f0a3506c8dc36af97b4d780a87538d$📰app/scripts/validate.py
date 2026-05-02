import re
import requests

FILE_TEXT = r"""# Try this app at: https://newssummarizationapp-l4haoqf2uzuxjeuopdonql.streamlit.app/
import streamlit as st
import requests

API_TOKEN = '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'

st.title('📰News Summarization!')
st.subheader("Got no time to read those lengthy news articles?🧐")
st.write("Copy and paste your news article here and I will tell you what happened.😎")
model_name = st.selectbox("Pick a summarization model📊", ["BART", "PEGASUS", "T5"])
txt = st.text_area("📃News to summarize:", height=200)
submitted = st.button("🤖Generate summarization!")

def query(API_URL, headers, payload):
    response = requests.post(API_URL, headers=headers, json=payload)
    return response.json()

if submitted:
    if txt:
        if model_name == "T5":
            API_URL = "https://api-inference.huggingface.co/models/A-C-E/t5-news"
            headers = {"Authorization": f"Bearer {API_TOKEN}"}
            summary = query(API_URL, headers, {"inputs": "summarize: "+ txt,
                                               "options": {"wait_for_model": True}})

        if model_name == "PEGASUS":
            API_URL = "https://api-inference.huggingface.co/models/A-C-E/pegasus-news"
            headers = {"Authorization": f"Bearer {API_TOKEN}"}
            summary = query(API_URL, headers, {"inputs": "summarize: "+ txt,
                                               "options": {"wait_for_model": True},
                                               'parameters': {'truncation': 'only_first'}})
        if model_name == "BART":
            API_URL = "https://api-inference.huggingface.co/models/A-C-E/bart-news"
            headers = {"Authorization": f"Bearer {API_TOKEN}"}
            summary = query(API_URL, headers, {"inputs": "summarize: "+ txt,
                                               "options": {"wait_for_model": True},
                                               'parameters': {'truncation': 'only_first'}})
        if len(summary):
            #st.info(summary)
            st.info(summary[0]['generated_text'])
            st.write("Disclaimer:")
            st.write("This app uses the AI Large Language Models to generate news summarization, the summarization is just for reference.")
            st.write("The app may generate misleading or inaccurate information, be careful!")
            st.write("The final right of interpretation belongs to the app owner.")
    else:
        st.warning("Please input some news!")  # must have text input
"""

HF_TOKEN = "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"

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api[_-]?)?key(?:[_-]?here)?|changeme|changeit|todo|tbd|placeholder|example|test|null|none)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'").strip()
    return bool(PLACEHOLDER_RE.match(s2))

def validate_hf_token(tok: str) -> bool:
    if not tok or is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", tok):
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

def find_targets(text: str):
    found = []
    # HuggingFace token literals
    for m in re.finditer(r"hf_[A-Za-z0-9]{20,200}", text):
        found.append(("huggingface_token", m.group(0)))
    # Generic token variables (avoid over-reporting)
    for m in re.finditer(r"(?i)\b(api_token|access_token|token)\b\s*=\s*['\"]([^'\"]+)['\"]", text):
        val = m.group(2).strip()
        if val and len(val) >= 8:
            found.append(("generic_token", val))
    # De-duplicate by value
    uniq = []
    seen = set()
    for t, v in found:
        if v not in seen:
            seen.add(v)
            uniq.append((t, v))
    return uniq

def main():
    try:
        targets = find_targets(FILE_TEXT)
        if not targets:
            print("[NOT_FOUND]")
            return

        for t, v in targets:
            ok = False
            if t == "huggingface_token" or (t == "generic_token" and v.startswith("hf_")):
                ok = validate_hf_token(v)
            else:
                # Generic secret minimal validation: non-placeholder and length>=8
                ok = (not is_placeholder(v)) and (len(v.strip()) >= 8)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID for this run if anything unexpected happens
        print("[INVALID]")

if __name__ == "__main__":
    main()