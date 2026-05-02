import re
import sys
import json
import base64
import requests

CONTENT = r'''<!DOCTYPE html>
<html>
<head>
	<title>ChatGPT Example</title>
	<style>
		/* Add your custom CSS here */
		#chat-window {
			height: 400px;
			overflow: auto;
			border: 1px solid black;
			padding: 10px;
		}

		.message {
			margin-bottom: 10px;
		}

		.message strong {
			margin-right: 10px;
		}

		.user-message {
			color: blue;
		}

		.bot-message {
			color: green;
		}
	</style>
</head>
<body>
	<div id="chat-window"></div>

	<script src="https://cdn.jsdelivr.net/npm/@openai/chat-api@0.4.4/build/chat.min.js"></script>
	<script>
		const chatClient = new window.OpenAIChat.default({
		  agentId: "17030016",
		  apiKey: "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",
		  onInit: function() {
		    chatClient.open();
		  }
		});

		chatClient.on("Message", function(data) {
		  const { speaker, text } = data.message;
		  const chatWindow = document.getElementById("chat-window");
		  const messageNode = document.createElement("div");
		  messageNode.classList.add("message");
		  if (speaker === "user") {
		    messageNode.classList.add("user-message");
		  } else {
		    messageNode.classList.add("bot-message");
		  }
		  messageNode.innerHTML = `<strong>${speaker}:</strong> ${text}`;
		  chatWindow.appendChild(messageNode);
		});

		chatClient.on("Error", function(data) {
		  console.error(data);
		});
	</script>
</body>
</html>
'''

PLACEHOLDER_PAT = re.compile(
    r'^(?:x{3,}|y{3,}|z{3,}|changeme|change_me|your[_-]?(?:api|access)?[_-]?key|your[_-]?token|'
    r'todo|tbd|placeholder|example|test|dummy|null|none|na|n/a|<.*?>)$',
    re.IGNORECASE
)

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'")
    if not v:
        return True
    if PLACEHOLDER_PAT.match(v):
        return True
    return False

def validate_openai_key_live(token: str) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not token.startswith("sk-"):
            return "[INVALID]"
        if len(token) < 20:
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": "Bearer " + token}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_openai_keys(text: str):
    # Prefer explicit apiKey assignment strings; avoid broad overmatching
    keys = set()
    for m in re.finditer(r'apiKey\s*:\s*"(?P<k>sk-[A-Za-z0-9_\-]{20,})"', text):
        keys.add(m.group("k"))
    for m in re.finditer(r'apiKey\s*=\s*"(?P<k>sk-[A-Za-z0-9_\-]{20,})"', text):
        keys.add(m.group("k"))
    return list(keys)

def main():
    try:
        found_any = False
        outputs = []

        openai_keys = extract_openai_keys(CONTENT)
        for k in openai_keys:
            found_any = True
            outputs.append(validate_openai_key_live(k))

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            for line in outputs:
                sys.stdout.write(line + "\n")
    except Exception:
        # Must not crash; if something unexpected happens, mark as INVALID (conservative)
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()