# Import
import os
import io
# Function for overwriting file


# Import Global
from google.genai import types
import os


# Google AI Guidelines for function
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Overwrites contents of a specified file relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            # working_directory is supplied internally by the agent, not by the LLM
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="file path to get content from, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="new file content to overwrite exisiting file content with",
            ),
        },
        required=["file_path", "content"]
    ),
)


def write_file(working_directory, file_path, content):

    try:

        # Returns path from working local disk to working directory
        working_directory_abs = os.path.abspath(working_directory)

        # Returns join of working directory path and current file path
        file_path_full = os.path.join(working_directory_abs, file_path)

        # Returns cleaned version of target file path and target file directory
        target_file = os.path.normpath(file_path_full)

        # Returns the longest common path shared by the working directory abs and target_directory
        common_directory = os.path.commonpath([working_directory_abs, target_file])

        # Validate if target directory is within working directory
        if common_directory != working_directory_abs:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        # Validate if the target directory is a directory
        if os.path.isdir(target_file) == True:
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        # Validate that all parent directories of the file path exist
        os.makedirs(name=working_directory_abs, exist_ok=True)

        # Edit file contents
        with open(target_file, "w") as file: # Open the file in "w" (write) mode
            file.truncate(0) # Delete old content
            file.write(content) # Add new content
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as error:
        return f"Error: {error}"
