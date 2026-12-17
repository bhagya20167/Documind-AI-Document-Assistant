
import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

from agents import calculator
from rag import get_answer

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

# Define calculator tool
calculator_tool = {
    "name": "calculator",
    "description": "Use this tool to perform basic mathematical calculations.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "expression": {
                "type": "STRING",
                "description": "Mathematical expression"
            }
        },
        "required": ["expression"]
    }
}

# Define document search tool
document_tool = {
    "name": "document_search",
    "description": "Search the uploaded document and answer questions using RAG.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "question": {
                "type": "STRING",
                "description": "Question about the uploaded document"
            }
        },
        "required": ["question"]
    }
}

tools = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(**calculator_tool),
            types.FunctionDeclaration(**document_tool)
        ]
    )
]

# Ask Gemini to decide which tool to use

def run_agent(question):

    # Keep conversation history for this request
    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=question)]
        )
    ]

    # Ask Gemini to process the question
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=types.GenerateContentConfig(
            tools=tools
        )
    )

    # Allow up to 5 rounds of tool calls
    for _ in range(5):

        # Check whether Gemini requested a tool
        if not response.function_calls:
            return response.text

        # Save Gemini's function-call message
        contents.append(response.candidates[0].content)

        function_responses = []

        # Execute requested tools
        for function_call in response.function_calls:

            function_name = function_call.name
            arguments = function_call.args

            try:
                if function_name == "calculator":

                    result = calculator(
                        arguments["expression"]
                    )

                elif function_name == "document_search":

                    result = get_answer(
                        arguments["question"]
                    )

                else:
                    result = "Unknown tool"

            except Exception as e:
                result = f"Tool execution error: {str(e)}"

            print(f"\nTool executed: {function_name}")

            # Prepare result for Gemini
            function_responses.append(
                types.Part.from_function_response(
                    name=function_name,
                    response={"result": str(result)}
                )
            )

        # Send tool results back to Gemini
        contents.append(
            types.Content(
                role="user",
                parts=function_responses
            )
        )

        # Gemini generates the final answer
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config=types.GenerateContentConfig(
                tools=tools
            )
        )

    return "Maximum tool-call limit reached."

if __name__ == "__main__":

    while True:

        question = input("\nAsk DocuMind Agent (exit to stop): ")

        if question.lower() == "exit":
            break

        print(run_agent(question))


