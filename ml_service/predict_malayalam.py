import joblib

model = joblib.load("ml_service/malayalam_fake_model.pkl")
vectorizer = joblib.load("ml_service/malayalam_vectorizer.pkl")

while True:
    text = input("\nEnter Malayalam News: ")

    if text.lower() == "exit":
        break

    vec = vectorizer.transform([text])
    pred = model.predict(vec)[0]

    if pred == 0:
        print("⚠️ Prediction: FAKE NEWS")
    else:
        print("✅ Prediction: REAL NEWS")
