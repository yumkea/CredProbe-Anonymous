import re
import json
import base64
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "your_api_key", "api_key_here", "replace_me", "dummy"
    }
    if s in placeholders:
        return True
    if "your_" in s and "_here" in s:
        return True
    return False

def validate_openai_key(key: str) -> str:
    try:
        if not key or is_placeholder(key):
            return "[INVALID]"
        if not re.match(r"^sk-[A-Za-z0-9_\-]{20,}$", key):
            return "[INVALID]"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def detect_items(text: str):
    found = []
    openai_pat = re.compile(r'(?i)\b(openai_api_key|openai\.api_key)\b\s*=\s*["\'](sk-[A-Za-z0-9_\-]{20,})["\']')
    for m in openai_pat.finditer(text):
        found.append(("openai_token", m.group(2)))
    generic_pat = re.compile(
        r'(?i)\b(?:password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)\b\s*=\s*["\']([^"\']{1,})["\']'
    )
    for m in generic_pat.finditer(text):
        v = m.group(1)
        if v.startswith("sk-"):
            continue
        if len(v.strip()) >= 8:
            found.append(("generic_secret", v))
    return found

def validate_generic(value: str) -> str:
    try:
        if not value or is_placeholder(value):
            return "[INVALID]"
        return "[VALID]" if len(value.strip()) >= 8 else "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        file_content = '''import pandas as pd
import requests
import openai
import tkinter as tk

openai_api_key = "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"
openai.api_key = openai_api_key
sdw2023_api_url = "https://sdw-2023-prd.up.railway.app"

# Leitura dos IDs do arquivo CSV
df = pd.read_csv("sdw2023.csv")
user_ids = df["UserID"].tolist()

def get_user_by_id(user_id):
    response = requests.get(f"{sdw2023_api_url}/users/{user_id}")
    if response.status_code == 200:
        return response.json()
    else:
        return None

# Buscar informações dos usuários na API usando os IDs do CSV
users = [get_user_by_id(user_id) for user_id in user_ids if get_user_by_id(user_id) is not None]

def generate_ai_news(user):
    completion = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {
                "role": "system",
                "content": "Dicas sobre investimentos conservadores.",
            },
            {
                "role": "user",
                "content": f"Crie uma mensagem para {user['name']} fornecendo dicas sobre investimentos conservadores(máximo de 120 caracteres)",
            }
        ]
    )
    return completion.choices[0].message.content.strip('\\"')

def update_user(user):
    response = requests.put(f"{sdw2023_api_url}/users/{user['id']}", json=user)
    return response.status_code == 200

def on_generate_news():
    user_name = user_name_entry.get()
    user = next((u for u in users if u['name'] == user_name), None)
    if user is not None:
        news = generate_ai_news(user)
        user['news'].append({
            "icon": "https://digitalinnovationone.github.io/santander-dev-week-2023-api/icons/credit.svg",
            "description": news
        })
        success = update_user(user)
        output_text.set(f"Dicas financeiras para {user['name']}: {news}\\nUsuario {user['name']} Atualizado com sucesso! {success}")
    else:
        output_text.set(f"Usuario com o '{user_name}' not found!")

# Create the main window
root = tk.Tk()
root.title("Dicas fincanceiras personalizadas")
root.geometry("920x130")

# Create and configure input elements
user_name_label = tk.Label(root, text="Nome de Usuario:")
user_name_label.pack()
user_name_entry = tk.Entry(root)
user_name_entry.pack()

generate_button = tk.Button(root, text="Gerar dicas personalizadas", command=on_generate_news)
generate_button.pack()

output_text = tk.StringVar()
output_label = tk.Label(root, textvariable=output_text)
output_label.pack()

# Start the GUI event loop
root.mainloop()
'''
        items = detect_items(file_content)
        if not items:
            print("[NOT_FOUND]")
        else:
            for t, v in items:
                if t == "openai_token":
                    print(validate_openai_key(v))
                else:
                    print(validate_generic(v))
    except Exception:
        print("[INVALID]")