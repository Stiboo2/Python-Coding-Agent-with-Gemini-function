import os
import subprocess
import sys

def run_python_file(working_directory: str, file_path: str, args=None):
    args = args or []

    abs_working_dir = os.path.abspath(working_directory)

    # Normalize path (strip leading / or \)
    safe_path = file_path.lstrip("/\\")
    abs_file_path = os.path.abspath(os.path.join(abs_working_dir, safe_path))

    # Safety check
    if not abs_file_path.startswith(abs_working_dir):
        return {"error": f'"{file_path}" is outside the working directory'}

    if not os.path.isfile(abs_file_path):
        return {"error": f'"{file_path}" is not a file'}

    if not abs_file_path.endswith(".py"):
        return {"error": f'"{file_path}" is not a Python file'}

    try:
        cmd = [sys.executable, abs_file_path] + list(map(str, args))

        proc = subprocess.run(
            cmd,
            cwd=abs_working_dir,
            capture_output=True,
            text=True,
            timeout=30,
        )

        return {
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "returncode": proc.returncode,
        }

    except Exception as e:
        return {"error": str(e)}


# Ollama tool schema
schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Execute a Python file inside the working directory and return stdout/stderr.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Relative path to the Python file."
                },
                "args": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional CLI arguments."
                }
            },
            "required": ["file_path"]
        }
    }
}
