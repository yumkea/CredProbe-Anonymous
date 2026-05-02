import re
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key", "api_key_here", "dummy", "sample"
    }
    if s in placeholders:
        return True
    if "your_" in s and "key" in s:
        return True
    return False

def validate_openai_key(key: str) -> str:
    if not key or is_placeholder(key):
        return "[INVALID]"
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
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
        keys = re.findall(r'(sk-[A-Za-z0-9_\-]{20,})', content)
        seen = set()
        for k in keys:
            if k in seen:
                continue
            seen.add(k)
            results.append(validate_openai_key(k))
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()