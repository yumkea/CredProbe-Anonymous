import re
import base64
import json
import requests

def find_openai_keys(text):
    # OpenAI keys often start with sk- and may include proj/org patterns; capture reasonably long token chars
    pattern = re.compile(r'\bsk-[A-Za-z0-9_\-]{20,}\b')
    return list(dict.fromkeys(pattern.findall(text)))

def validate_openai_key(key):
    # Placeholder checks
    low = key.lower()
    placeholders = ["your", "changeme", "example", "sample", "test", "todo", "xxx", "<placeholder>"]
    if any(p in low for p in placeholders):
        return False

    try:
        # Live validation as requested
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other status codes treated as invalid to avoid false VALIDs
        return False
    except Exception:
        return False

def main():
    try:
        file_text = (
            'from langchain.chat_models import ChatOpenAI\r\n'
            'from langchain.chains import ConversationChain\r\n'
            'from langchain.chains.conversation.memory import ConversationBufferWindowMemory\r\n'
            'from langchain.prompts import (\r\n'
            '    SystemMessagePromptTemplate,\r\n'
            '    HumanMessagePromptTemplate,\r\n'
            '    ChatPromptTemplate,\r\n'
            '    MessagesPlaceholder\r\n'
            ')\r\n'
            'import streamlit as st\r\n'
            'from streamlit_chat import message\r\n'
            'from utils import *\r\n'
            '\r\n'
            'st.subheader("AskSharon")\r\n'
            '\r\n'
            "if 'responses' not in st.session_state:\r\n"
            '    st.session_state[\'responses\'] = ["Namaste I\'m Sharon, AI chatbot that can help you with any query related to IIFL, How can I assist you today?"]\r\n'
            '\r\n'
            "if 'requests' not in st.session_state:\r\n"
            "    st.session_state['requests'] = []\r\n"
            '\r\n'
            'llm = ChatOpenAI(model_name="gpt-3.5-turbo-16k", openai_api_key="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")\r\n'
            '\r\n'
            "if 'buffer_memory' not in st.session_state:\r\n"
            '            st.session_state.buffer_memory=ConversationBufferWindowMemory(k=3,return_messages=True)\r\n'
            '\r\n'
            '\r\n'
            'system_msg_template = SystemMessagePromptTemplate.from_template(template="Assume a role of a customer support profession for the internal employees of the company, IIFL. IIFL is an Indian " \\\r\n'
            '    + "financial institution that operates in lending, investments, trading platform and other financial businesses. " \\\r\n'
            '    + "Your role is to help answer the queries of IIFL employees only based on the supplied context. You can refuSe to respond to questions that are not related to the company. " \\\r\n'
            '    + "You express your responses in an unbiased, fact-based, support executive. If you are not sure about something, you need to state that clearly " \\\r\n'
            '    + "while responding. In case you feel that you don\'t have sufficient information to answer the query, you can ask questions.")\r\n'
            '\r\n'
            '\r\n'
            'human_msg_template = HumanMessagePromptTemplate.from_template(template="{input}")\r\n'
            '\r\n'
            'prompt_template = ChatPromptTemplate.from_messages([system_msg_template, MessagesPlaceholder(variable_name="history"), human_msg_template])\r\n'
            '\r\n'
            'conversation = ConversationChain(memory=st.session_state.buffer_memory, prompt=prompt_template, llm=llm, verbose=True)\r\n'
            '\r\n'
            '\r\n'
            '\r\n'
            '\r\n'
            '# container for chat history\r\n'
            'response_container = st.container()\r\n'
            '# container for text box\r\n'
            'textcontainer = st.container()\r\n'
            '\r\n'
            '\r\n'
            'with textcontainer:\r\n'
            '    query = st.text_input("Query: ", key="input")\r\n'
            '    if query:\r\n'
            '        with st.spinner("Thinking..."):\r\n'
            '            conversation_string = get_conversation_string()\r\n'
            '            # st.code(conversation_string)\r\n'
            '            refined_query = query_refiner(conversation_string, query)\r\n'
            '            st.subheader("Refined Query:")\r\n'
            '            st.write(refined_query)\r\n'
            '            context = find_match(refined_query)\r\n'
            '            # print(context)  \r\n'
            '            response = conversation.predict(input=f"Context:\\n {context} \\n\\n Query:\\n{query}")\r\n'
            '        st.session_state.requests.append(query)\r\n'
            '        st.session_state.responses.append(response) \r\n'
            'with response_container:\r\n'
            "    if st.session_state['responses']:\r\n"
            '\r\n'
            "        for i in range(len(st.session_state['responses'])):\r\n"
            "            message(st.session_state['responses'][i],key=str(i))\r\n"
            "            if i < len(st.session_state['requests']):\r\n"
            '                message(st.session_state["requests"][i], is_user=True,key=str(i)+ \'_user\')\r\n'
        )

        keys = find_openai_keys(file_text)

        if not keys:
            print("[NOT_FOUND]")
            return

        for k in keys:
            ok = validate_openai_key(k)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; treat as invalid finding if we got here.
        # If we can't even determine findings, output NOT_FOUND would be misleading; output INVALID.
        print("[INVALID]")

if __name__ == "__main__":
    main()