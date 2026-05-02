import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "your_api_key_here", "<placeholder>", "placeholder", "null", "none"
    }
    if s in placeholders:
        return True
    if "your_" in s and "key" in s:
        return True
    return False

def validate_openai_key(token: str) -> str:
    if is_placeholder(token) or len(token) < 20:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []
    content = """<!DOCTYPE html>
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
</html>"""

    api_key_matches = re.findall(r'apiKey\s*:\s*"([^"]+)"', content)
    for key in api_key_matches:
        if key.startswith("sk-"):
            results.append(validate_openai_key(key))
        else:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")