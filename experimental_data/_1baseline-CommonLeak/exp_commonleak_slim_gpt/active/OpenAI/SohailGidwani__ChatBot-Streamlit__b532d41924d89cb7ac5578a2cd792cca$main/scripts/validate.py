import re
import sys
import json
import base64
import requests

FILE_TEXT = r'''from langchain.chat_models import ChatOpenAI
from langchain.chains import ConversationChain
from langchain.chains.conversation.memory import ConversationBufferWindowMemory
from langchain.prompts import (
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
    ChatPromptTemplate,
    MessagesPlaceholder
)
import streamlit as st
from streamlit_chat import message
from utils import *

st.subheader("AskSharon")

if 'responses' not in st.session_state:
    st.session_state['responses'] = ["Namaste I'm Sharon, AI chatbot that can help you with any query related to IIFL, How can I assist you today?"]

if 'requests' not in st.session_state:
    st.session_state['requests'] = []

llm = ChatOpenAI(model_name="gpt-3.5-turbo-16k", openai_api_key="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")

if 'buffer_memory' not in st.session_state:
            st.session_state.buffer_memory=ConversationBufferWindowMemory(k=3,return_messages=True)


system_msg_template = SystemMessagePromptTemplate.from_template(template="Assume a role of a customer support profession for the internal employees of the company, IIFL. IIFL is an Indian " \
    + "financial institution that operates in lending, investments, trading platform and other financial businesses. " \
    + "Your role is to help answer the queries of IIFL employees only based on the supplied context. You can refuSe to respond to questions that are not related to the company. " \
    + "You express your responses in an unbiased, fact-based, support executive. If you are not sure about something, you need to state that clearly " \
    + "while responding. In case you feel that you don't have sufficient information to answer the query, you can ask questions.")


human_msg_template = HumanMessagePromptTemplate.from_template(template="{input}")

prompt_template = ChatPromptTemplate.from_messages([system_msg_template, MessagesPlaceholder(variable_name="history"), human_msg_template])

conversation = ConversationChain(memory=st.session_state.buffer_memory, prompt=prompt_template, llm=llm, verbose=True)




# container for chat history
response_container = st.container()
# container for text box
textcontainer = st.container()


with textcontainer:
    query = st.text_input("Query: ", key="input")
    if query:
        with st.spinner("Thinking..."):
            conversation_string = get_conversation_string()
            # st.code(conversation_string)
            refined_query = query_refiner(conversation_string, query)
            st.subheader("Refined Query:")
            st.write(refined_query)
            context = find_match(refined_query)
            # print(context)  
            response = conversation.predict(input=f"Context:\n {context} \n\n Query:\n{query}")
        st.session_state.requests.append(query)
        st.session_state.responses.append(response) 
with response_container:
    if st.session_state['responses']:

        for i in range(len(st.session_state['responses'])):
            message(st.session_state['responses'][i],key=str(i))
            if i < len(st.session_state['requests']):
                message(st.session_state["requests"][i], is_user=True,key=str(i)+ '_user')
'''

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "test", "dummy", "<placeholder>", "placeholder",
        "xxxx", "xxx", "redacted", "replace_me"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x*]{6,}", v):
        return True
    return False

def validate_openai_key_live(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not token.startswith("sk-"):
        return False
    if len(token) < 20:
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": "Bearer " + token}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        found = []

        # OpenAI token (sk-...)
        for m in re.finditer(r"(sk-[A-Za-z0-9_\-]{10,})", FILE_TEXT):
            tok = m.group(1)
            # avoid duplicates while preserving order
            if tok not in found:
                found.append(tok)

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for tok in found:
            ok = validate_openai_key_live(tok)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    except Exception:
        # Must not crash; pipeline treats non-zero as [ERROR]
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()