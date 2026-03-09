# Import Global
from google.genai import types
import os


# Google AI Guidelines for function
schema_get_files_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Displays contents of a specified file relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            # working_directory is supplied internally by the agent, not by the LLM
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="file path to get content from, relative to the working directory",
            ),
        },
        required=["file_path"]
    ),
)

# Function for returning file info
def get_file_content(working_directory, file_path):

    try:

        # Returns path from working local disk to working directory
        working_directory_abs = os.path.abspath(working_directory)

        # Returns join of working directory path and current file path
        file_path_full = os.path.join(working_directory_abs, file_path)

        # Returns cleaned version of working directory path
        target_file = os.path.normpath(file_path_full)

        # Returns the longest common path shared by the working directory abs and target_directory
        common_directory = os.path.commonpath([working_directory_abs, target_file])

        # Validate if target directory is within working directory
        if common_directory != working_directory_abs:
            return f'Error: Cannot list "{file_path}" as it is outside the permitted working directory'

        # Validate if the target directory is a directory
        if os.path.isfile(target_file) == False:
            return f'Error: "{file_path}" is not a directory'

        # Read file contents
        MAX_CHARS = 10000
        with open(target_file, "r") as file: # Open the file in "r" (read) mode
            content = file.read(MAX_CHARS)
            if file.read(MAX_CHARS + 1) != content:
                content += f"[...File {file} truncated at {MAX_CHARS} characters]"
        return content

    except Exception as error:
        return f"Error: {error}"

