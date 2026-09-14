# LAIYT

**L**ocal **AI** **I**n **Y**our **T**erminal — a minimal CLI for chatting with your local Ollama models, with persistent history.

## Why

I wanted a lightweight way to compare local models (currently testing `llama3.2:1b` and others) without opening a browser or writing a new script every time. LAIYT keeps conversation history across sessions and lets you switch models per-run.

## Features

- Chat with any locally running Ollama model from the terminal
- Streams responses token-by-token
- Persists conversation history to `history.json` (with timestamps)
- Override the system prompt per session
- Clear history on demand

## Requirements

- Python 3.12+
- [Ollama](https://ollama.com) running locally (`ollama serve`)
- [uv](https://docs.astral.sh/uv/)

## Install & Run

```bash
git clone https://github.com/KhaledKiyo/laiyt.git
cd laiyt
uv sync
uv run laiyt
```

## Usage

```bash
uv run laiyt --model llama3.2:1b
uv run laiyt --system "You are a helpful pirate."
uv run laiyt --clear
```

| Flag       | Short | Description                                  |
| ---------- | ----- | -------------------------------------------- |
| `--model`  | `-m`  | Ollama model to use (default: `llama3.2:1b`) |
| `--system` | `-s`  | Override system prompt for this session      |
| `--clear`  | `-c`  | Clear history before starting                |

In-chat commands: `/exit` or `/e` to quit, `/clear` or `/c` to wipe history.

## What I learned

First real Python project — argparse, file I/O, error handling, and refactoring a function-based script into a class once state got messy. Part of a self-directed AI engineering roadmap.

## License

MIT
