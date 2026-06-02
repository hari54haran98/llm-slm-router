"""
Confidence scoring for SLM answers
Uses multiple signals to detect uncertainty
"""


def calculate_confidence(answer, question):
    """Calculate confidence score (0-1) based on multiple signals"""

    # Fix: Empty answer should be 0 confidence
    if not answer or len(answer.strip()) == 0:
        return 0.0

    # Rest of the code continues...
    confidence = 1.0
    # ... existing code ...

def calculate_confidence(answer, question):
    """
    Calculate confidence score (0-1) based on multiple signals
    Higher score = more confident
    """
    confidence = 1.0

    # Signal 1: Answer too short (less than 20 chars) - low confidence
    if len(answer.strip()) < 20:
        confidence -= 0.3

    # Signal 2: Answer contains uncertainty phrases
    uncertainty_phrases = [
        "i think", "i believe", "maybe", "perhaps", "possibly",
        "not sure", "don't know", "unsure", "unclear",
        "i'm not certain", "it could be", "might be"
    ]
    answer_lower = answer.lower()
    for phrase in uncertainty_phrases:
        if phrase in answer_lower:
            confidence -= 0.2
            break  # Only subtract once

    # Signal 3: Answer contains "I don't know"
    if "don't know" in answer_lower or "not sure" in answer_lower:
        confidence -= 0.3

    # Signal 4: Answer has question marks (asking user for info)
    if "?" in answer and len(answer) < 100:
        confidence -= 0.2

    # Signal 5: Answer is very long (more detailed = more confident)
    if len(answer) > 500:
        confidence += 0.1

    # Ensure confidence stays between 0 and 1
    confidence = max(0.0, min(1.0, confidence))

    return round(confidence, 2)


def should_fallback(confidence, model_type):
    """
    Determine if we should fallback to LLM
    """
    # For SLM: fallback if confidence < 0.7
    if model_type == "SLM" and confidence < 0.7:
        return True
    # For LLM: never fallback (already the best model)
    return False


# Test the confidence calculator
if __name__ == "__main__":
    test_cases = [
        ("The capital of France is Paris.", "What is capital of France?", 0.95),
        ("I think the capital of France might be Paris.", "What is capital of France?", 0.6),
        ("I don't know", "What is capital of France?", 0.3),
        ("Paris", "What is capital of France?", 0.7),
        ("", "What is capital of France?", 0.0),
    ]

    print("=" * 50)
    print("CONFIDENCE SCORING TEST")
    print("=" * 50)

    for answer, question, expected in test_cases:
        confidence = calculate_confidence(answer, question)
        status = "✅" if confidence == expected else "⚠️"
        print(f"{status} Answer: '{answer[:50]}...'")
        print(f"   Confidence: {confidence} (Expected: {expected})")
        print()