import openai
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize NVIDIA client - FIXED: using variable name, not the key value
client = openai.OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY")
)

# Use SLM (Gemma-2B) as classifier
SLM_MODEL = "google/gemma-2-2b-it"


def classify_question(question):
    """
    Use SLM to classify question type.
    Returns: simple, complex, code, or financial
    """

    prompt = f"""Classify this question into exactly ONE category:

Categories:
- simple: Basic fact, definition, or yes/no question
- complex: Requires explanation, reasoning, or comparison
- code: Asks to write, debug, or explain code
- financial: About banking, loans, interest, investments, or RBI

Question: "{question}"

Answer with only the category name (simple/complex/code/financial):"""

    try:
        response = client.chat.completions.create(
            model=SLM_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=20
        )

        category = response.choices[0].message.content.strip().lower()

        # Validate category
        if category in ["simple", "complex", "code", "financial"]:
            return category
        else:
            return "simple"  # default

    except Exception as e:
        print(f"Error: {e}")
        return "simple"


# Test the classifier
if __name__ == "__main__":
    test_questions = [
        "What is KYC in banking?",
        "Explain how neural networks work in detail",
        "Write a Python function to calculate factorial",
        "What is the current repo rate set by RBI?",
        "What is the capital of France?",
        "Compare HDFC and SBI home loan interest rates"
    ]

    print("=" * 50)
    print("SLM CLASSIFIER TEST")
    print("=" * 50)

    for q in test_questions:
        category = classify_question(q)
        print(f"\nQ: {q}")
        print(f"Category: {category.upper()}")