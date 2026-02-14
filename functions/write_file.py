import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes the content passed to this function to a file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to get to the file, default is 'lorem.txt'.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content that will be written to file.",
            ),
        },
    ),
)


def write_file(working_directory, file_path, content):
    try:
        # Safeguards so that the LLM cannot look through anything
        # other than the directory that we want
        working_dir_abs = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(
            os.path.join(working_dir_abs, file_path))
        valid_target_file = (
            os.path.commonpath(
                [working_dir_abs, target_file_path]) == working_dir_abs
        )
        # Checks for file validity
        if not valid_target_file:
            return f'Error: Cannot write "{file_path}" as it is outside the permitted working directory'
        if os.path.isdir(target_file_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        os.makedirs(file_path, exist_ok=True)

        with open(target_file_path, "w") as f:
            f.write(content)

        return f'Successfully wrote to "{target_file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: {e} when writing file"
