import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a python file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to get to the file, default is 'lorem.txt'.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional arguments passed to the python program.",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
        required=["file_path"],
    ),
)


def run_python_file(working_directory, file_path, args=None):
    try:
        # Safeguards so that the LLM cannot look through anything other than the directory that we want
        working_dir_abs = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(
            os.path.join(working_dir_abs, file_path))
        valid_target_file = (
            os.path.commonpath(
                [working_dir_abs, target_file_path]) == working_dir_abs
        )

        # Checks for directory validity
        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file_path]

        if args != None:
            command.extend(args)

        res = subprocess.run(
            command, capture_output=True, text=True, timeout=30, cwd=working_dir_abs
        )
        res_string = ""
        if res.returncode != 0:
            res_string += f"Process exited with code {res.returncode}"
        stdout = res.stdout
        stderr = res.stderr
        if stdout == "" and stderr == "":
            res_string += "No output produced"
        else:
            res_string += f"STDOUT:{stdout}"
            res_string += f"STDERR:{stderr}"

        return res_string

    except Exception as e:
        return f"Error: {e} when trying to run the code"
