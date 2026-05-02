import re
import json
import base64
import requests

def is_placeholder(v):
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "your_api_key", "api_key_here", "null", "none"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_openai_key(key):
    try:
        if is_placeholder(key):
            return False
        if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key):
            return False
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def detect_generic_assignments(text):
    findings = []
    pattern = re.compile(
        r'(?im)\b(password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)\b\s*[:=]\s*["\']([^"\']+)["\']'
    )
    for m in pattern.finditer(text):
        name = m.group(1).lower()
        value = m.group(2).strip()
        findings.append((name, value))
    return findings

def main():
    content = r'''import pandas as pd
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
    return completion.choices[0].message.content.strip('\"')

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
        output_text.set(f"Dicas financeiras para {user['name']}: {news}\nUsuario {user['name']} Atualizado com sucesso! {success}")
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
    outputs = []

    openai_keys = re.findall(r'\bsk-[A-Za-z0-9_\-]{20,}\b', content)
    for k in openai_keys:
        outputs.append("[VALID]" if validate_openai_key(k) else "[INVALID]")

    generic = detect_generic_assignments(content)
    for name, value in generic:
        if value in openai_keys:
            continue
        if is_placeholder(value) or len(value) < 8:
            outputs.append("[INVALID]")
        else:
            outputs.append("[VALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for o in outputs:
            print(o)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")