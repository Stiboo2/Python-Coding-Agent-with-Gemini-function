# main.py
import sys
import json
import requests

from prompts import system_prompt

from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file

from call_function import call_function

OLLAMA_URL = "http://localhost:11434/api/chat"
WORKING_DIR = "calculator"
MAX_ITERS = 20


def main():
    if len(sys.argv) < 2:
        print("I need a prompt")
        sys.exit(1)

    prompt = sys.argv[1]
    verbose = len(sys.argv) == 3 and sys.argv[2] == "--verbose"

    tools_payload = [
        schema_get_files_info,
        schema_get_file_content,
        schema_write_file,
        schema_run_python_file,
    ]

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt},
    ]

    files_discovered_root = False
    files_discovered_pkg = False
    render_py_read = False

    for iteration in range(MAX_ITERS):
        print(f"\n--- Iteration {iteration + 1}/{MAX_ITERS} ---")

        payload = {
            "model": "llama3.2",
            "messages": messages,
            "tools": tools_payload,
            "stream": False,
        }

        try:
            response = requests.post(OLLAMA_URL, json=payload)
            response.raise_for_status()
            data = response.json()
        except Exception as e:
            print("Error calling Ollama:", e)
            break

        message = data.get("message", {})
        messages.append(message)

        # Discover root
        if not files_discovered_root:
            print("- Auto-calling function: get_files_info (root)")
            result = call_function({"name": "get_files_info", "args": {}}, verbose)
            print(json.dumps(result, indent=2))
            messages.append({
                "role": "tool",
                "name": "get_files_info",
                "content": json.dumps(result)
            })
            files_discovered_root = True
            continue

        # Discover pkg
        if not files_discovered_pkg:
            print("- Auto-calling function: get_files_info (pkg)")
            result = call_function(
                {"name": "get_files_info", "args": {"directory": "pkg"}},
                verbose
            )
            print(json.dumps(result, indent=2))
            messages.append({
                "role": "tool",
                "name": "get_files_info",
                "content": json.dumps(result)
            })
            files_discovered_pkg = True
            continue

        # 🔥 Force read pkg/render.py exactly once
        if not render_py_read:
            print("- Auto-calling function: get_file_content (pkg/render.py)")
            result = call_function(
                {"name": "get_file_content", "args": {"file_path": "pkg/render.py"}},
                verbose
            )
            print(json.dumps(result, indent=2))
            messages.append({
                "role": "tool",
                "name": "get_file_content",
                "content": json.dumps(result)
            })
            render_py_read = True
            continue

        # Process model tool calls
        tool_calls = message.get("tool_calls", [])
        for tool_call in tool_calls:
            func_name = tool_call["function"]["name"]
            func_args = tool_call["function"]["arguments"]

            print(f"- Calling function: {func_name}")
            result = call_function({"name": func_name, "args": func_args}, verbose)
            print(json.dumps(result, indent=2))

            messages.append({
                "role": "tool",
                "name": func_name,
                "content": json.dumps(result)
            })

        final_text = message.get("content", "").strip()
        if final_text:
            print("\nFinal response:")
            print(final_text)
            return

    print("\nReached max iterations. Stopping.")


if __name__ == "__main__":
    main()
