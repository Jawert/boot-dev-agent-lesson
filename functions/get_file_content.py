import os
from google.genai import types

MAX_CHARS = 10000

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Gets the content of a file, up to 10000 characters.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to get to the file, default is 'lorem.txt'.",
            ),
        },
    ),
)


def get_file_content(working_directory="calculator", file_path="lorem.txt"):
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
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(target_file_path, "r") as f:
            file_content_string = f.read(MAX_CHARS)
            if f.read(1):
                file_content_string += (
                    f'[...File "{file_path}" truncated at {
                        MAX_CHARS} characters]'
                )
        return file_content_string

    except Exception as e:
        return f"Error: {e} in parsing file"
