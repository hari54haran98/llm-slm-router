import openai
import os
from dotenv import load_dotenv

load_dotenv()

client = openai.OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY")
)

# Test these code-capable models
code_models = [
    "meta/llama-3.3-70b-instruct",
    "mistralai/mixtral-8x7b-instruct-v0.1",
    "meta/llama-3.1-8b-instruct",
    "nvidia/llama-3.1-nemotron-70b-instruct"
]

print("Testing code models...")
for model in code_models:
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Write a Python function to add two numbers"}],
            max_tokens=100,
            temperature=0.1
        )
        print(f"✅ {model} WORKS")
        print(f"   Response: {response.choices[0].message.content[:80]}...")
        print()
    except Exception as e:
        print(f"❌ {model} FAILED: {e}")
        print()