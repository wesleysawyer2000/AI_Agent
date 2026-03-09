# Import Global
from google import genai
from google.genai import types
from dotenv import load_dotenv
import os
import io
import argparse

#Import Local
import prompts
from functions.call_functions import available_functions
from functions.call_functions import call_function

def main():


    # API / Connection Variables
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError("API Key Not Found")
    client = genai.Client(api_key=api_key)


    # User Input
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")


    # Verbose Toggle
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")


    # Input Arguments
    args = parser.parse_args()


    # Message Storage
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]


    # Conversation Loop
    x = 0
    for x in range (20):


        # Message and Response
        response = client.models.generate_content(model="gemini-2.5-flash", # Google AI model to use
                                                  contents=messages, # User prompt
                                                  config=types.GenerateContentConfig(
                                                      tools=[available_functions], # Functions permitted to access
                                                      system_instruction=prompts.system_prompt # Conversation rules / guidelines
                                                      )
                                                  )


        # Conversation History
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)


        # Token Counter
        metadata = response.usage_metadata
        if metadata == None:
            raise RuntimeError("Metadata Returned No Values")
        prompt_tokens = metadata.prompt_token_count
        response_tokens = metadata.candidates_token_count


        # functions called by AI + Console print
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {prompt_tokens}")
            print(f"Response tokens: {response_tokens}")

        function_result_list = []
        if response.function_calls:
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, args.verbose)
                if (
                        not function_call_result.parts
                        or not function_call_result.parts[0].function_response
                        or not function_call_result.parts[0].function_response.response
                ):
                    raise Exception("function call failed")
                function_result_list.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
        elif response.text:
            print(f"Response: {response.text}")
            break
        else:
            raise RuntimeError("Response had neither function calls nor text")

        # Function use History
        if function_result_list:
            messages.append(types.Content(role="user", parts=function_result_list))

    x += 1
    if x == 20:
        print("Maximum conversation length reached")

if __name__ == "__main__":
    main()
