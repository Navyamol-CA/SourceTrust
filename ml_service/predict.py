import joblib

# Load English model
en_model = joblib.load("models/model_en.pkl")
en_vectorizer = joblib.load("models/vectorizer_en.pkl")

# Load Malayalam model
ml_model = joblib.load("models/model_mal.pkl")
ml_vectorizer = joblib.load("models/vectorizer_mal.pkl")


def predict_text(text, lang="en"):
    if lang == "ml":
        X = ml_vectorizer.transform([text])
        return ml_model.predict(X)[0]
    else:
        X = en_vectorizer.transform([text])
        return en_model.predict(X)[0]
    
# if __name__ == "__main__":
#     samples = [
#         "കേരളത്തിൽ പുതിയ റോഡ് പദ്ധതി പ്രഖ്യാപിച്ചു",
#         "വാട്‌സ്ആപ്പ് സന്ദേശം: നാളെ മുതൽ പെട്രോൾ സൗജന്യം"
#     ]

#     for s in samples:
#         pred = predict_text(s, lang="ml")

#         print("\nText:", s)
#         print("Fake-like" if pred == 0 else "Real-like")

