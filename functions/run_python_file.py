# Import
import os
import io
import subprocess


# Import Global
from google.genai import types
import os


# Google AI Guidelines for function
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run code of a specified python file relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            # working_directory is supplied internally by the agent, not by the LLM
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="file path to get content from, relative to the working directory"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Arguments to pass to the specified python file being run",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Specific argument to pass to the specified python file being run"
                )
            ),
        },
        required=["file_path"]
    ),
)


# Function for running python file
def run_python_file(working_directory, file_path, args=None):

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
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        # Validate if the target directory is a directory
        if os.path.isfile(target_file) == False:
            return f'Error: "{file_path}" does not exist or is not a regular file'

        # Validate the file is a python file
        if target_file[-3:] != ".py":
            return f'Error: "{file_path}" is not a Python file'

        # Run the file
        command = ["python", file_path_full]
        if args is list:
            command.extend(args)
        complete = subprocess.run(args=command, capture_output=True, timeout=30, text=True, cwd=working_directory_abs)

        # File Output
        message_list = []
        if complete.returncode != 0:
            message_list.append(f"Process exited with code {complete.returncode}")
        if complete.stdout == None or complete.stderr == None:
            message_list.append(f"No output produced")
        else:
            message_list.append(f"STDOUT: {complete.stdout}, STDERR: {complete.stderr}")
        message_string = " ".join(message_list)
        return message_string


    except Exception as error:
        return f"Error: {error}"