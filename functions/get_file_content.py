import os
from config import MAX_CHARS

def get_file_content(working_directory: str, file_path: str):
    abs_working_dir = os.path.abspath(working_directory)

    # Normalize path (handles /pkg/render.py)
    safe_path = file_path.lstrip("/\\")
    abs_file_path = os.path.abspath(os.path.join(abs_working_dir, safe_path))

    # Safety check
    if not abs_file_path.startswith(abs_working_dir):
        return {"error": f'"{file_path}" is outside the working directory'}

    if not os.path.isfile(abs_file_path):
        return {"error": f'"{file_path}" is not a file'}

    try:
        with open(abs_file_path, "r", encoding="utf-8") as f:
            content = f.read(MAX_CHARS)

        if len(content) == MAX_CHARS:
            content += f"\n\n[... truncated at {MAX_CHARS} characters ...]"

        return {"content": content}

    except Exception as e:
        return {"error": str(e)}


# Ollama tool schema
schema_get_file_content = {
    "type": "function",
    "function": {
        "name": "get_file_content",
        "description": "Read a file inside the working directory (safe, sandboxed).",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Relative path to the file."
                }
            },
            "required": ["file_path"]
        }
    }
}
