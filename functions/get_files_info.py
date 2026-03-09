# Import Global
from google.genai import types
import os


# Google AI Guidelines for function
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            # working_directory is supplied internally by the agent, not by the LLM
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

# Function for returning file info
def get_files_info(working_directory, directory="."):

    try:

        # Returns path from working local disk to working directory
        working_directory_abs = os.path.abspath(working_directory)

        # Returns join of working directory path and current directory path
        working_directory_full = os.path.join(working_directory_abs, directory)

        # Returns cleaned version of working directory path
        target_directory = os.path.normpath(working_directory_full)

        # Returns the longest common path shared by the working directory abs and target_directory
        common_directory = os.path.commonpath([working_directory_abs, target_directory])

        # Validate if target directory is within working directory
        if common_directory != working_directory_abs:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        # Validate if the target directory is a directory
        if os.path.isdir(target_directory) == False:
            return f'Error: "{directory}" is not a directory'

        # Returns details of items within the target directory
        directory_items = []
        for item in os.listdir(target_directory):
            item_directory = os.path.join(target_directory, item) # Join item back to parent
            file_size = os.path.getsize(item_directory)
            is_directory = os.path.isdir(item_directory)
            directory_items.append(f"{item}: file_size={file_size}, is_dir={is_directory}")
        return directory_items

    except Exception as error:
        return f"Error: {error}"


