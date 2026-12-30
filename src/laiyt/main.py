import argparse
import datetime
import json

import requests as req

SYSTEM_PROMPT = {
    "role": "system",
    "content": "be so minimal and simple, do NOT add any extra content.",
}

PATH = "history.json"


class History:
    def __init__(self, path) -> None:
        self.path = path
        self.data: dict = {}
        self.system_prompt = dict(SYSTEM_PROMPT)

    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                his = json.load(f)

            messages = his.get("messages", [])

            if not messages:
                messages.append(dict(self.system_prompt))
            elif messages[0].get("role") != "system":
                self.system_prompt = dict(SYSTEM_PROMPT)
                messages.insert(0, dict(self.system_prompt))
            else:
                self.system_prompt = messages[0]

            his["messages"] = messages
            print("history found.")

        except (FileNotFoundError, json.JSONDecodeError):
            print("No history found. Creating initial history...")
            his = {"messages": [dict(self.system_prompt)]}

        self.data = his
        return self

    def clear(self):
        self.data["messages"] = [dict(self.system_prompt)]

    def set_system(self, content):
        self.system_prompt = {"role": "system", "content": content}
        self.data["messages"][0] = dict(self.system_prompt)

    def add(self, role, content):
        self.data["messages"].append(
            {
                "role": role,
                "content": content,
                "timestamp": datetime.datetime.now().isoformat(),
            }
        )

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=4, ensure_ascii=False)


def parse_args():
    parser = argparse.ArgumentParser(description="Laiyt v0.1.0")
    parser.add_argument(
        "--model",
        "-m",
        default="qwen3.5:4b",
        help="Ollama model name (default: qwen3.5:4b)",
    )
    parser.add_argument(
        "--system",
        "-s",
        default=None,
        help="Override the system prompt for this session",
    )
    parser.add_argument(
        "--clear",
        "-c",
        action="store_true",
        help="Clear chat history before starting.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    url = "http://localhost:11434/api/chat"

    history = History(PATH).load()

    if args.clear:
        history.clear()
        history.save()
        print("History cleared before starting.")

    if args.system:
        history.set_system(args.system)

    while True:
        try:
            user_input = input("\nEnter your message: ")
        except (KeyboardInterrupt, EOFError):
            print("\nBye!")
            break

        if not user_input.strip():
            continue

        command = user_input.strip().lower()
        if command in ["/exit", "/e"]:
            print("Bye!")
            break

        if command in ["/clear", "/c"]:
            history.clear()
            history.save()
            print("History cleared.")
            continue

        history.add("user", user_input)

        prompt = {
            "model": args.model,
            "messages": [
                {"role": m["role"], "content": m["content"]}
                for m in history.data["messages"]
            ],
            "stream": True,
            "think": False,
        }

        full_assistant_response = ""
        try:
            with req.post(url, json=prompt, stream=True) as response:
                response.raise_for_status()
                for line in response.iter_lines():
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    content = data.get("message", {}).get("content", "")
                    print(content, end="", flush=True)
                    full_assistant_response += content
        except req.exceptions.RequestException as e:
            print(f"Error: {e}")
            history.data["messages"].pop()
            continue
        print()

        history.add("assistant", full_assistant_response)
        history.save()

if __name__ == "__main__":
    main()
