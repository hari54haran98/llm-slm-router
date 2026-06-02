import openai
import os
import time
import csv
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
import confidence  # ← NEW: Import confidence module

# Load environment variables
load_dotenv()

# Initialize NVIDIA client
client = openai.OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY")
)

# Model definitions
SLM_MODEL = "google/gemma-2-2b-it"
LLM_COMPLEX_MODEL = "meta/llama-3.1-70b-instruct"
LLM_CODE_MODEL = "meta/llama-3.3-70b-instruct"
LLM_FINANCIAL_MODEL = "meta/llama-3.1-8b-instruct"
LLM_FALLBACK_MODEL = "meta/llama-3.1-70b-instruct"  # ← NEW: Fallback model

MODEL_INFO = {
    SLM_MODEL: {"type": "SLM", "cost_per_1k_tokens": 0.0001},
    LLM_COMPLEX_MODEL: {"type": "LLM", "cost_per_1k_tokens": 0.0008},
    LLM_CODE_MODEL: {"type": "LLM", "cost_per_1k_tokens": 0.0008},
    LLM_FINANCIAL_MODEL: {"type": "LLM", "cost_per_1k_tokens": 0.0002},
    LLM_FALLBACK_MODEL: {"type": "LLM", "cost_per_1k_tokens": 0.0008}
}


def log_request(question, category, model, model_type, latency_ms, cost_usd, success, confidence_score=None,
                fallback_used=False):
    """Log request to CSV file for analytics"""
    log_file = "request_logs.csv"
    file_exists = Path(log_file).exists()

    with open(log_file, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(
                ["timestamp", "question", "category", "model", "model_type", "latency_ms", "cost_usd", "success",
                 "confidence", "fallback_used"])
        writer.writerow([
            datetime.now().isoformat(),
            question[:200],
            category,
            model,
            model_type,
            round(latency_ms, 2),
            round(cost_usd, 8),
            success,
            confidence_score,
            fallback_used
        ])


def classify_question(question):
    """Use SLM to classify question type"""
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
        if category in ["simple", "complex", "code", "financial"]:
            return category
        return "simple"
    except Exception as e:
        print(f"Classifier error: {e}")
        return "simple"


def get_model_for_category(category):
    """Return the appropriate model for the category"""
    if category == "simple":
        return SLM_MODEL
    elif category == "complex":
        return LLM_COMPLEX_MODEL
    elif category == "code":
        return LLM_CODE_MODEL
    elif category == "financial":
        return LLM_FINANCIAL_MODEL
    return SLM_MODEL


def call_model(model, question):
    """Call a model and return answer, latency, cost"""
    start_time = time.time()

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": question}],
            temperature=0.7,
            max_tokens=500
        )
        answer = response.choices[0].message.content
        success = True
    except Exception as e:
        answer = f"Error: {e}"
        success = False

    latency_ms = (time.time() - start_time) * 1000

    # Calculate cost
    total_tokens = (len(question) + len(answer)) // 4
    cost_per_1k = MODEL_INFO.get(model, {}).get("cost_per_1k_tokens", 0.0005)
    estimated_cost = (total_tokens / 1000) * cost_per_1k

    return answer, latency_ms, estimated_cost, success


def route_question(question):
    """
    Route question with confidence scoring and fallback
    """
    # Step 1: Classify the question
    category = classify_question(question)

    # Step 2: Get initial model based on category
    initial_model = get_model_for_category(category)
    initial_model_type = MODEL_INFO.get(initial_model, {}).get("type", "Unknown")

    # Step 3: Get answer from initial model
    answer, latency_ms, estimated_cost, success = call_model(initial_model, question)

    # Step 4: Calculate confidence score
    confidence_score = confidence.calculate_confidence(answer, question)

    # Step 5: Check if fallback needed
    fallback_used = False
    final_model = initial_model
    final_model_type = initial_model_type
    final_answer = answer
    final_latency = latency_ms
    final_cost = estimated_cost

    if confidence.should_fallback(confidence_score, initial_model_type):
        print(f"⚠️ Low confidence ({confidence_score}) — Escalating to LLM fallback")
        fallback_used = True
        final_model = LLM_FALLBACK_MODEL
        final_model_type = MODEL_INFO.get(LLM_FALLBACK_MODEL, {}).get("type", "LLM")

        # Get answer from fallback LLM
        fallback_answer, fallback_latency, fallback_cost, fallback_success = call_model(LLM_FALLBACK_MODEL, question)
        final_answer = fallback_answer
        final_latency = fallback_latency
        final_cost = fallback_cost
        success = fallback_success
        confidence_score = 0.95  # LLM answers are trusted more

    result = {
        "question": question,
        "category": category,
        "model_used": final_model,
        "model_type": final_model_type,
        "answer": final_answer,
        "latency_ms": round(final_latency, 2),
        "estimated_cost_usd": round(final_cost, 8),
        "success": success,
        "confidence": confidence_score,
        "fallback_used": fallback_used
    }

    # Log the request
    log_request(
        question=question,
        category=category,
        model=final_model,
        model_type=final_model_type,
        latency_ms=final_latency,
        cost_usd=final_cost,
        success=success,
        confidence_score=confidence_score,
        fallback_used=fallback_used
    )

    return result


# Test the router with confidence + fallback
if __name__ == "__main__":
    test_questions = [
        "What is KYC in banking?",
        "Explain how neural networks work in detail",
        "Write a Python function to calculate factorial",
        "What is the capital of France?",
        "What is the meaning of life?",
        "How do I fix my Python code?"
    ]

    print("=" * 60)
    print("LLM-SLM ROUTER TEST (WITH CONFIDENCE + FALLBACK)")
    print("=" * 60)

    for q in test_questions:
        print(f"\n{'=' * 50}")
        result = route_question(q)
        print(f"Q: {result['question']}")
        print(f"Category: {result['category'].upper()}")
        print(f"Model: {result['model_used'].split('/')[-1]}")
        print(f"Model Type: {result['model_type']}")
        print(f"Confidence: {result['confidence']}")
        print(f"Fallback Used: {result['fallback_used']}")
        print(f"Latency: {result['latency_ms']}ms")
        print(f"Cost: ${result['estimated_cost_usd']}")
        print(f"A: {result['answer'][:150]}...")

    print("\n" + "=" * 50)
    print("📊 ROUTER SUMMARY")
    print("=" * 50)
    print("✅ Simple questions → SLM (Gemma-2B) → fast & cheap")
    print("✅ Low confidence → Automatic fallback to LLM")
    print("✅ Complex/code/financial → Direct to LLM")
    print("\n📁 Check 'request_logs.csv' for detailed analytics")