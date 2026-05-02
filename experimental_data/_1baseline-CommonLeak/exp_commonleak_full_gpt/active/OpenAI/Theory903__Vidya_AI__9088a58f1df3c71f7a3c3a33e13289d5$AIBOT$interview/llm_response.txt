import re
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key-here", "your_api_key_here",
        "todo", "tbd", "example", "test", "xxx", "<placeholder>", "placeholder", "replace_me",
        "insert", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str) or not key:
        return False
    if is_placeholder(key):
        return False
    # Loose format check for modern OpenAI keys (sk-..., including sk-proj-)
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
        return False
    if re.search(r"\s", key):
        return False

    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
    except Exception:
        return False

    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    return False

def main():
    findings = []

    content = r'''import os
import openai
import streamlit as st

os.environ["OPENAI_API_KEY"] = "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"
openai.api_key = os.getenv("OPENAI_API_KEY")

st.title("Interview Preparation")
st.markdown(f"<style>.st-emotion-cache-k7vsyb span  {{font-family: bold; font-size: 48px;color:#d1e2f7;text-align:center;text-shadow: 4px 5px 5px #4c5662 }}</style>", unsafe_allow_html=True)


st.markdown(f"<style>.st-emotion-cache-ffhzg2 {{background-image: url('https://images.pexels.com/photos/6044198/pexels-photo-6044198.jpeg?auto=compress&cs=tinysrgb&w=1260&h=750&dpr=2');background-size: cover; border: 5px solid #252222;border-radius:60px  }}</style>", unsafe_allow_html=True)

text_input = st.text_input("how can i help you",placeholder = "talk with me", key = "input")

role = st.selectbox("ROLE",index = None, options = ("user","developer"))


if role and text_input:
    
    message = {}
    
    message["role"] = role
    message["content"] = "generate interview Question"+text_input
    
    response = openai.ChatCompletion.create(
        
        model="gpt-3.5-turbo",
        messages=[message],
        temperature=0.5,
        max_tokens=1024)


    if "history" not in st.session_state:
        st.session_state["history"] = []
        
    if "generated" not in st.session_state:
        st.session_state["generated"] = ["Hello how can i help you"]
        
    if "past" not in st.session_state:
        st.session_state["past"] = ["Hey ! :wave: "]
        
        
    #response_container = st.container()
    
    container = st.container()
    
    with container:
        st.title("Thanks for asking")
        st.write(response["choices"][0]["message"]["content"])
        
'''
    # Extract OpenAI key set into env var
    m = re.search(r'OPENAI_API_KEY"\]\s*=\s*"([^"]+)"', content)
    if m:
        key = m.group(1)
        findings.append(("openai_api_key", key))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "openai_api_key":
                ok = validate_openai_key(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and avoid printing [ERROR]
        print("[INVALID]")