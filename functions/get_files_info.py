import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)


def get_files_info(working_directory, directory="."):
    try:
        # Safeguards so that the LLM cannot look through anything other than the directory that we want
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        valid_target_dir = (
            os.path.commonpath([working_dir_abs, target_dir]
                               ) == working_dir_abs
        )

        # Checks for directory validity
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        items_in_dir = []
        for item in os.listdir(target_dir):
            full_path = os.path.join(target_dir, item)
            items_in_dir.append(
                f"- {item}: file_size={os.path.getsize(full_path)}, is_dir={
                    os.path.isdir(full_path)
                }"
            )
        return "\n".join(items_in_dir)
    except Exception as e:
        return f"Error: {e}"
