import re
import requests

FILE_TEXT = r'''import pandas as pd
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

OPENAI_KEY = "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"

PLACEHOLDER_RE = re.compile(r'^(?:x+|your[_-]?key[_-]?here|change(?:me)?|todo|example|test|placeholder|null|none)$', re.I)

def is_plausible_openai_key(k: str) -> bool:
    if not isinstance(k, str):
        return False
    if PLACEHOLDER_RE.match(k.strip()):
        return False
    if not k.startswith("sk-"):
        return False
    if len(k) < 20:
        return False
    # Avoid overly broad: allow typical characters seen in OpenAI keys
    if not re.fullmatch(r"[A-Za-z0-9_\-\.]+", k):
        return False
    return True

def validate_openai_key_live(k: str) -> bool:
    # Live validation: call models endpoint. Timeout required.
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {k}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses treated as invalid (cannot confirm usable)
        return False
    except Exception:
        return False

def main():
    try:
        found = []

        # Detect OpenAI token(s) from file text (but embed values directly)
        if is_plausible_openai_key(OPENAI_KEY) and OPENAI_KEY in FILE_TEXT:
            found.append(("openai", OPENAI_KEY))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            try:
                if kind == "openai":
                    ok = validate_openai_key_live(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()