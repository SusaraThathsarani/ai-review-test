import os
from dotenv import load_dotenv
from openai import OpenAI
import json

# Load API key from .env file
load_dotenv()
# Point the OpenAI client to Groq's servers
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

def analyze_log(log_text):
    print("Analyzing log...")
    
    # Step 2 & 4: System Prompt and JSON enforcement
    system_prompt = """
    You are an expert DevOps engineer. 
    Analyze the provided error log and output your findings strictly in JSON format.
    The JSON must contain the keys: "root_cause", "step_by_step_reasoning", and "suggested_patch".
    """

    # Step 3: Chain-of-Thought (CoT) reasoning injected into User Prompt
    user_prompt = f"""
    Here is the raw error log:
    {log_text}

    Before providing the patch, explain your reasoning step-by-step.
    1. Identify the exact service and exception failing.
    2. Explain why it failed.
    3. Provide the exact fix.
    """

    # API Call
    response = client.chat.completions.create(
        # Use Llama 3 instead of GPT
        model="openai/gpt-oss-20b",
        response_format={ "type": "json_object" },
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.2 # Low temperature reduces hallucinations
    )

    return response.choices[0].message.content

if __name__ == "__main__":
    # Step 1: Ingestion
    with open("sample_log.txt", "r") as file:
        raw_log = file.read()

    # Run pipeline
    result = analyze_log(raw_log)
    
    # Parse and print the clean JSON output
    parsed_result = json.loads(result)
    print(json.dumps(parsed_result, indent=2))