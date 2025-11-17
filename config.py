import os

# === LLM configuration ===

# Base URL for an OpenAI-compatible /v1/chat/completions endpoint.
# You will later point this to:
# - OpenAI (e.g. https://api.openai.com)
# - OR a local server (e.g. http://localhost:11434) with an OpenAI-compatible API.
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434")

# Default model name. Change this to whatever your backend supports.
LLM_MODEL = os.getenv("LLM_MODEL", "your-coder-model")

# Optional API key for remote providers (OpenAI, Groq, etc.).
# For local servers that ignore auth, you can leave this unset.
LLM_API_KEY = os.getenv("LLM_API_KEY")

# === Prompt / tool result limits ===

# How many characters of a tool result we send back to the LLM in one message.
MAX_TOOL_RESULT_CHARS = int(os.getenv("MAX_TOOL_RESULT_CHARS", "4000"))

# === Shell safety configuration ===

# Commands that are always considered "safe" (prefix match).
# These generally don't modify system state dangerously.
SAFE_COMMAND_PREFIXES = [
    "pytest",
    "python -m pytest",
    "python -m unittest",
    "npm test",
    "npm run",
    "yarn test",
    "pnpm test",
    "npm run lint",
    "git status",
    "git diff",
]

# Substrings that, if present anywhere in a command, make it blocked.
ALWAYS_BLOCK_SUBSTRINGS = [
    "rm -rf",
    "rm -r /",
    "mkfs",
    "shutdown",
    "reboot",
    ":(){ :|:& };:",  # fork bomb
]
