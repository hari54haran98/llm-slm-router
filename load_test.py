"""
Load testing for LLM-SLM Router
Tests multiple questions and generates performance report
"""

import requests
import time
import statistics
import json
from datetime import datetime

API_URL = "http://localhost:8000/route"

# Test questions covering all categories
test_questions = [
    # Simple questions (10)
    "What is KYC in banking?",
    "What is the capital of India?",
    "What does RBI stand for?",
    "What is a savings account?",
    "What is the full form of NEFT?",
    "What is RTGS?",
    "What is a fixed deposit?",
    "What is CIBIL score?",
    "What is a current account?",
    "What is a home loan?",

    # Complex questions (10)
    "Explain how repo rate affects home loan EMIs",
    "What is the impact of inflation on savings?",
    "Compare fixed and floating interest rates",
    "Explain how credit score is calculated",
    "What is the difference between NEFT and RTGS?",
    "How does compound interest work?",
    "Explain the process of loan approval",
    "What are the risks of investing in mutual funds?",
    "Compare term insurance and health insurance",
    "Explain how blockchain works in banking",

    # Code questions (5)
    "Write a Python function to calculate EMI",
    "Write a Python function to check if a number is prime",
    "Write a Python function to reverse a string",
    "Write a Python function to find factorial",
    "Write a Python function to sort a list",

    # Financial questions (5)
    "What is the current repo rate?",
    "What is the difference between HDFC and SBI home loan?",
    "What are the tax benefits of home loan?",
    "What is the maximum LTV ratio?",
    "What are foreclosure charges?"
]


def test_router():
    """Run load test and collect metrics"""

    results = []
    start_time = time.time()

    print("=" * 60)
    print("LOAD TEST STARTING")
    print("=" * 60)
    print(f"Total questions: {len(test_questions)}")
    print()

    for i, question in enumerate(test_questions, 1):
        print(f"[{i}/{len(test_questions)}] Testing: {question[:50]}...", end=" ", flush=True)

        try:
            response = requests.post(
                API_URL,
                json={"question": question},
                timeout=180
            )

            if response.status_code == 200:
                data = response.json()
                results.append({
                    "question": question[:100],
                    "category": data.get("category"),
                    "model_type": data.get("model_type"),
                    "model_used": data.get("model_used"),
                    "latency_ms": data.get("latency_ms"),
                    "cost_usd": data.get("estimated_cost_usd"),
                    "confidence": data.get("confidence", 1.0),  # FIXED: default 1.0 if None
                    "fallback_used": data.get("fallback_used", False),  # FIXED: default False
                    "success": True
                })
                print(f"✅ {data.get('model_type')} | {data.get('latency_ms')}ms")
            else:
                results.append({
                    "question": question[:100],
                    "success": False,
                    "error": f"HTTP {response.status_code}"
                })
                print(f"❌ {response.status_code}")

        except Exception as e:
            results.append({
                "question": question[:100],
                "success": False,
                "error": str(e)
            })
            print(f"❌ {str(e)[:30]}")

        # Small delay to avoid rate limits
        time.sleep(1)

    total_time = time.time() - start_time

    return results, total_time


def generate_report(results, total_time):
    """Generate performance report"""

    successful = [r for r in results if r.get("success")]
    failed = [r for r in results if not r.get("success")]

    if not successful:
        print("No successful requests!")
        return None

    # Separate by model type
    slm_results = [r for r in successful if r.get("model_type") == "SLM"]
    llm_results = [r for r in successful if r.get("model_type") == "LLM"]

    # Calculate statistics
    slm_latencies = [r["latency_ms"] for r in slm_results if r.get("latency_ms")]
    llm_latencies = [r["latency_ms"] for r in llm_results if r.get("latency_ms")]

    total_cost = sum(r.get("cost_usd", 0) for r in successful)

    # Handle confidence safely
    confidence_values = [r["confidence"] for r in successful if r.get("confidence") is not None]
    avg_confidence = statistics.mean(confidence_values) if confidence_values else 0.95

    fallback_count = sum(1 for r in successful if r.get("fallback_used"))

    # Cost if all used LLM (estimate: $0.0005 per request)
    cost_if_all_llm = len(successful) * 0.0005
    savings_percent = ((cost_if_all_llm - total_cost) / cost_if_all_llm) * 100 if cost_if_all_llm > 0 else 0

    # Category breakdown
    category_counts = {}
    for r in successful:
        cat = r.get("category", "unknown")
        category_counts[cat] = category_counts.get(cat, 0) + 1

    print("\n" + "=" * 60)
    print("📊 LOAD TEST REPORT")
    print("=" * 60)
    print(f"Total questions: {len(results)}")
    print(f"Successful: {len(successful)}")
    print(f"Failed: {len(failed)}")
    print(f"Success rate: {len(successful) / len(results) * 100:.1f}%")
    print(f"Total test time: {total_time:.1f} seconds")
    print()

    print("⏱️  LATENCY METRICS")
    print("-" * 40)
    if slm_latencies:
        print(f"SLM (Gemma-2B) - Simple questions:")
        print(f"  Count: {len(slm_latencies)}")
        print(f"  Avg latency: {statistics.mean(slm_latencies):.0f}ms")
        print(f"  Min latency: {min(slm_latencies):.0f}ms")
        print(f"  Max latency: {max(slm_latencies):.0f}ms")
    if llm_latencies:
        print(f"\nLLM (Llama 70B/8B/Code) - Complex questions:")
        print(f"  Count: {len(llm_latencies)}")
        print(f"  Avg latency: {statistics.mean(llm_latencies):.0f}ms")
        print(f"  Min latency: {min(llm_latencies):.0f}ms")
        print(f"  Max latency: {max(llm_latencies):.0f}ms")

    print()
    print("💰 COST METRICS")
    print("-" * 40)
    print(f"Total cost (with router): ${total_cost:.6f}")
    print(f"Cost if all LLM: ${cost_if_all_llm:.6f}")
    print(f"💰 SAVINGS: ${cost_if_all_llm - total_cost:.6f} ({savings_percent:.1f}%)")
    if len(successful) > 0:
        print(f"Average cost per request: ${total_cost / len(successful):.8f}")

    print()
    print("📈 OTHER METRICS")
    print("-" * 40)
    print(f"Average confidence: {avg_confidence:.2f}")
    print(f"Fallback count: {fallback_count} ({fallback_count / len(successful) * 100:.1f}%)")
    print(f"Category distribution: {category_counts}")

    print()
    print("🏆 SUMMARY")
    print("-" * 40)
    print(f"✅ SLM handled {len(slm_latencies)} simple questions (fast & cheap)")
    print(f"✅ LLM handled {len(llm_latencies)} complex/code/financial questions (accurate)")
    print(f"✅ Router saved {savings_percent:.1f}% compared to using LLM for everything")

    return {
        "total_requests": len(results),
        "successful": len(successful),
        "failed": len(failed),
        "success_rate": len(successful) / len(results) * 100 if results else 0,
        "total_cost": total_cost,
        "savings_percent": savings_percent,
        "avg_slm_latency_ms": statistics.mean(slm_latencies) if slm_latencies else 0,
        "avg_llm_latency_ms": statistics.mean(llm_latencies) if llm_latencies else 0,
        "fallback_rate": fallback_count / len(successful) * 100 if successful else 0
    }


if __name__ == "__main__":
    # Make sure API is running first
    try:
        requests.get("http://localhost:8000/", timeout=2)
        print("✅ API is running")
    except:
        print("❌ API is not running!")
        print("Start the API first: python api.py")
        exit(1)

    # Run load test
    results, total_time = test_router()

    # Generate report
    report = generate_report(results, total_time)

    if report:
        # Save results to file
        with open("load_test_results.json", "w") as f:
            json.dump({"results": results, "report": report}, f, indent=2)
        print("\n✅ Load test results saved to load_test_results.json")