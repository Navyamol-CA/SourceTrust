import joblib
import os
from preprocessing import clean_text
from predict import predict_content
from collections import Counter

# Load model and vectorizer (just in case) - ensure paths are relative to this file
BASE_DIR = os.path.dirname(__file__)
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
VECT_PATH = os.path.join(BASE_DIR, "vectorizer.pkl")

model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECT_PATH)


def aggregate_source(contents):
    """
    contents: list of text articles/posts from a single source
    Returns:
        - credibility_score (0 to 1, higher = more credible)
        - explanation dict
    """
    if not contents:
        return {"credibility_score": 0, "explanation": "No content provided"}

    predictions = []
    fake_probs = []

    for text in contents:
        result = predict_content(text)
        predictions.append(result["prediction"])
        fake_probs.append(result["prob_fake"])

    total = len(predictions)
    num_real = predictions.count(1)
    num_fake = predictions.count(0)

    # Credibility score = % of real content
    credibility_score = num_real / total

    # Explanation
    explanation = {
        "total_contents": total,
        "num_real": num_real,
        "num_fake": num_fake,
        "avg_fake_probability": sum(fake_probs)/total
    }

    return {"credibility_score": round(credibility_score, 3), "explanation": explanation}


# Example usage
if __name__ == "__main__":
    # Sample list of contents from a source
    sample_contents = [
        "ഇന്ത്യയിലെ പുതിയ വാർത്തകളിൽ പുതിയ നിയമം...",
        "അസത്യ വാർത്ത: കളർ ചേഞ്ച് ചെയ്യുന്ന പുതിയ ടെക്...",
        "കേരളത്തിൽ മഴ ശക്തമായ സാധ്യത..."
    ]

    result = aggregate_source(sample_contents)
    print(result)
