import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
import joblib

# Load dataset
df = pd.read_csv("data/processed/final_train_mal.csv")

X = df["text"]
y = df["label"]

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Vectorize text
vectorizer = TfidfVectorizer(max_features=5000)
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# Train model
model = LogisticRegression()
model.fit(X_train_vec, y_train)

# Predict
y_pred = model.predict(X_test_vec)

print("\n✅ Model Evaluation:\n")
print(classification_report(y_test, y_pred))

# Save model + vectorizer
joblib.dump(model, "ml_service/malayalam_fake_model.pkl")
joblib.dump(vectorizer, "ml_service/malayalam_vectorizer.pkl")

print("\n✅ Model Saved Successfully!")
