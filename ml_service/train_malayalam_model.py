import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
import joblib
from pathlib import Path
import sys
import os

# Add ml_service to path for imports
sys.path.append(os.path.dirname(__file__))

from preprocessing import clean_text
from feature_extraction import get_malayalam_vectorizer

# Load dataset
try:
    df = pd.read_csv("../data/processed/final_train_mal.csv")
except FileNotFoundError:
    df = pd.read_csv("data/processed/final_train_mal.csv")

# Clean text data
print("Cleaning Malayalam text data...")
df['clean_text'] = df['text'].apply(lambda x: clean_text(x, remove_stopwords=False, language='ml'))

# Remove empty texts
df = df[df['clean_text'].str.len() > 10]

X = df["clean_text"]
y = df["label"]

print(f"Dataset size: {len(X)} samples")
print(f"Class distribution: {y.value_counts().to_dict()}")

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Create and fit vectorizer with word n-grams (1,2)
print("Creating Malayalam TF-IDF vectorizer with n-grams (1,2)...")
vectorizer = get_malayalam_vectorizer()
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

print(f"Vectorizer feature count: {len(vectorizer.get_feature_names_out())}")

# Train model
print("Training Malayalam logistic regression model...")
model = LogisticRegression(max_iter=1000, random_state=42)
model.fit(X_train_vec, y_train)

# Predict
y_pred = model.predict(X_test_vec)

print("\n✅ Malayalam Model Evaluation:\n")
print(classification_report(y_test, y_pred))

# Save model + vectorizer to models directory
models_dir = Path("../models")
models_dir.mkdir(exist_ok=True)

joblib.dump(model, models_dir / "model_mal.pkl")
joblib.dump(vectorizer, models_dir / "vectorizer_mal.pkl")

print(f"\n✅ Malayalam model saved to {models_dir / 'model_mal.pkl'}")
print(f"✅ Malayalam vectorizer saved to {models_dir / 'vectorizer_mal.pkl'}")
