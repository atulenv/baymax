import json
from typing import Dict, Any, List

import config
from prompts import make_system_prompt
from llm.client import call_llm
from tools.filesystem import list_dir, read_file, write_file
from tools.shell import run_shell
from tools.safety import needs_confirmation


# Map from action name (string) to the actual Python function.
TOOLS: Dict[str, Any] = {
    "list_dir": list_dir,
    "read_file": read_file,
    "write_file": write_file,
    "run_shell": run_shell,
}


def _truncate_tool_result(result: Any) -> str:
    """
    Convert tool result to a JSON string and truncate it so we don't
    blow up the prompt context.
    """
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if len(text) > config.MAX_TOOL_RESULT_CHARS:
        text = text[: config.MAX_TOOL_RESULT_CHARS] + "\n... [truncated]"
    return text


def run_agent(goal: str) -> None:
    """
    Main loop for Baymax:

    1. Build system prompt + initial user message.
    2. Ask the LLM what action to take (as JSON).
    3. Parse JSON: {thoughts, action, args}.
    4. Execute the corresponding tool (if any).
    5. Send tool result back to LLM.
    6. Repeat until action == "done".
    """
    system_prompt = make_system_prompt()

    messages: List[Dict[str, str]] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Your task: {goal}"},
    ]

    step = 0

    while True:
        step += 1
        print(f"\n=== Baymax step {step} ===")

        # 1. Ask the LLM what to do next
        raw = call_llm(messages)
        print(f"[RAW LLM OUTPUT]\n{raw}\n")

        # 2. Parse JSON
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError:
            print("[ERROR] LLM did not return valid JSON. Asking it to correct.")
            messages.append({"role": "assistant", "content": raw})
            messages.append({
                "role": "user",
                "content": (
                    "Your last response was not valid JSON. "
                    "Reply again with ONLY valid JSON according to the schema."
                ),
            })
            continue

        thoughts = obj.get("thoughts", "")
        action = obj.get("action", "")
        args = obj.get("args") or {}

        print(f"[THOUGHTS] {thoughts}")
        print(f"[ACTION] {action} {args}")

        # 3. Handle "done"
        if action == "done":
            print("[BAYMAX] Task complete (agent signaled 'done').")
            break

        # 4. Validate action
        if action not in TOOLS:
            print(f"[ERROR] Unknown action '{action}'.")
            messages.append({"role": "assistant", "content": raw})
            messages.append({
                "role": "user",
                "content": (
                    f"Unknown action '{action}'. "
                    f"Use one of: {list(TOOLS.keys())} or 'done'. "
                    "Return valid JSON."
                ),
            })
            continue

        tool_fn = TOOLS[action]

        # 5. Execute tool (with confirmation for risky ones) + robust error handling
        try:
            if action in ("write_file", "run_shell"):
                # For run_shell, we decide if this needs confirmation using safety rules
                if action == "run_shell":
                    cmd = args.get("command", "")
                    if needs_confirmation(cmd):
                        print(f"[REQUEST] Baymax wants to run shell command: {cmd!r}")
                        choice = input("Allow this command? [y/N]: ").strip().lower()
                        if choice != "y":
                            print("[USER] Denied command.")
                            tool_result = {"error": "User denied this shell command."}
                        else:
                            tool_result = tool_fn(**args)
                    else:
                        # Command is whitelisted (e.g. pytest, npm test)
                        tool_result = tool_fn(**args)
                else:
                    # write_file always asks for confirmation
                    path = args.get("path")
                    print(f"[REQUEST] Baymax wants to write to file: {path!r}")
                    choice = input("Allow this file write? [y/N]: ").strip().lower()
                    if choice != "y":
                        print("[USER] Denied file write.")
                        tool_result = {"error": "User denied this file write."}
                    else:
                        tool_result = tool_fn(**args)
            else:
                # "safe" tools: list_dir, read_file
                tool_result = tool_fn(**args)

        except Exception as e:
            # Catch any runtime errors from tools (e.g., FileNotFoundError)
            print(f"[TOOL ERROR] {type(e).__name__}: {e}")
            tool_result = {
                "error": str(e),
                "exception_type": type(e).__name__,
                "action": action,
                "args": args,
            }

        # 6. Show result locally
        print("[TOOL RESULT]")
        print(_truncate_tool_result(tool_result))

        # 7. Feed tool result back to the LLM
        messages.append({"role": "assistant", "content": raw})
        messages.append({
            "role": "user",
            "content": "Tool result:\n" + _truncate_tool_result(tool_result),
        })
