import re
import requests

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "api_key_here", "replace_me", "dummy"
    }
    return v in placeholders or not v

def validate_openai_key(key: str) -> bool:
    if is_placeholder(key):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []
    try:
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

        openai_keys = re.findall(r'sk-[A-Za-z0-9_\-]{20,}', content)
        for k in openai_keys:
            results.append("[VALID]" if validate_openai_key(k) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()