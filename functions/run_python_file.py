import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes Python files with optional arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING
            ),
            "args":types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING)
            )
        },
    required = ["file_path"]
    )
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))
        # Will be True or False
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs

        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_dir):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_dir.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'

       
        command = ["python", target_dir]
        if args:
            command.extend(args)

        completed = subprocess.run(command, cwd=working_dir_abs, capture_output=True, text=True, timeout=30) # The return value from run(), representing a process that has finished (CompletedProcess Object)

        output_str = []
        if completed.returncode != 0:
            output_str.append(f'Process exited with code {completed.returncode}')
        elif completed.stdout == "" and completed.stderr == "":
            output_str.append('No output produced')
        elif completed.stdout == "":
            output_str.append(f'STDERR: \n{completed.stderr}')
        else:
            output_str.append(f'STDOUT: \n{completed.stdout}')

        return "\n".join(output_str)

    except Exception as e:
        return f"Error: executing Python file: {e}"
