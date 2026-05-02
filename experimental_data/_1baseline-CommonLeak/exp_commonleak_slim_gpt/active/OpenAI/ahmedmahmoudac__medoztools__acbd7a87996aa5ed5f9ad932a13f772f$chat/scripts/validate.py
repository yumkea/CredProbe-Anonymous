import re
import sys
import json
import base64
import requests

FILE_TEXT = r'''<!DOCTYPE html>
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

def is_placeholder(s: str) -> bool:
	s2 = s.strip().lower()
	if not s2:
		return True
	placeholders = [
		"changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
		"your token", "yourtoken", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
		"placeholder", "example", "test", "dummy", "replace_me", "replace-me"
	]
	return any(p in s2 for p in placeholders)

def validate_openai_key_live(token: str) -> bool:
	if is_placeholder(token):
		return False
	if not token.startswith("sk-"):
		return False
	if len(token) < 20:
		return False
	try:
		r = requests.get(
			"https://api.openai.com/v1/models",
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

def find_openai_keys(text: str):
	# Prefer explicit apiKey: "..."
	keys = []
	for m in re.finditer(r'apiKey\s*:\s*"([^"]+)"', text):
		val = m.group(1).strip()
		if val.startswith("sk-"):
			keys.append(val)
	if not keys:
		# Fallback: any sk- token-like sequence
		for m in re.finditer(r'\bsk-[A-Za-z0-9_\-]{20,}\b', text):
			keys.append(m.group(0))
	# De-dup preserve order
	seen = set()
	out = []
	for k in keys:
		if k not in seen:
			seen.add(k)
			out.append(k)
	return out

def main():
	try:
		findings = []

		openai_keys = find_openai_keys(FILE_TEXT)
		for k in openai_keys:
			ok = validate_openai_key_live(k)
			findings.append(ok)

		if not findings:
			sys.stdout.write("[NOT_FOUND]\n")
			return

		for ok in findings:
			sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
	except Exception:
		# Must exit 0; do not print [ERROR]
		try:
			sys.stdout.write("[INVALID]\n")
		except Exception:
			pass

if __name__ == "__main__":
	main()