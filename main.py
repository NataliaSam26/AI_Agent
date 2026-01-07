import os
from dotenv import load_dotenv
from google import genai
import argparse # for the user-input
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

load_dotenv()
api_key = os.environ.get('GEMINI_API_KEY')

client = genai.Client(api_key=api_key)

# User Input
parser = argparse.ArgumentParser(description="AI Agent")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()
# Now we can access `args.user_prompt`, ...


def main():
    if api_key is None:
        raise RuntimeError("The API-KEY was not found! Try inserting a valid key.")

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    # Iterate on a task until it's done working and the agent has a final response for the user (20 iterations)
    try:
        got_final = False
        for _ in range(20):
            response = client.models.generate_content(
            model='gemini-2.5-flash', contents=messages, config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt))

            if response.usage_metadata is None:
                raise RuntimeError("Failed API request!")

            if args.verbose: # prints usage stuff...
                print(f"User prompt: {args.user_prompt}")
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

            if len(response.candidates) != 0:
                for cand in response.candidates:
                    messages.append(cand.content)

            
            # After verbose block, always decide between function calls or text:
            if response.function_calls:
                function_results = [] 
                for function_call in response.function_calls:
                    function_call_result = call_function(function_call, verbose=args.verbose)
                    if len(function_call_result.parts) == 0:
                        raise Exception("Empty list returned.")
                    
                    if function_call_result.parts[0].function_response is None:
                        raise Exception(f"Item {function_call_result.parts[0].function_response} is None.")

                    if function_call_result.parts[0].function_response.response is None:
                        raise Exception("Actual function result is None.")

                    function_results.append(function_call_result.parts[0])
                

                    if args.verbose:
                        print(f"-> {function_call_result.parts[0].function_response.response}")

                messages.append(types.Content(role="user", parts=function_results))
            else:
                print(f"Final response:\n{response.text}")
                got_final = True
                break

    except Exception as e:
        print(f"Error occurred: {e}")



    if not got_final:
        print("Program failure. The system could not provide a response.")
        sys.exit(1)  # exit the program with a code of 1 to indicate failure
       
    


if __name__ == "__main__":
    main()
