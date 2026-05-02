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

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|your[_-]?(?:api[_-]?key|token|secret|password)[_-]?here|changeme|change[_-]?me|todo|tbd|null|none|example|test|placeholder|<.*?>)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'").strip()
    return bool(PLACEHOLDER_RE.match(s2))

def validate_hf_token(token: str) -> bool:
    if not token.startswith("hf_") or len(token) < 10 or is_placeholder(token):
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

def find_hf_tokens(text: str):
    candidates = set(re.findall(r"hf_[A-Za-z0-9]{10,}", text))
    return sorted(candidates)

def main():
    try:
        found_any = False

        hf_tokens = find_hf_tokens(FILE_TEXT)
        for tok in hf_tokens:
            found_any = True
            ok = validate_hf_token(tok)
            print("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()