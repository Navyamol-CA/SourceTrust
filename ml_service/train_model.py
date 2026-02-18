import pandas as pd
import joblib
from sklearn.linear_model import LogisticRegression
from preprocessing import clean_text
from feature_extraction import get_vectorizer
from pathlib import Path

script_dir = Path(__file__).resolve().parent
data_path = script_dir.parent / "data" / "raw" / "final_train_data.csv"
if not data_path.exists():
    raise FileNotFoundError(f"Training data not found at {data_path}")
data = pd.read_csv(data_path)

data["clean_text"] = data["text"].apply(clean_text)

X = data["clean_text"]
y = data["label"]

vectorizer = get_vectorizer()
X_vec = vectorizer.fit_transform(X)

model = LogisticRegression(max_iter=1000)
model.fit(X_vec, y)

joblib.dump(model, "model.pkl")
joblib.dump(vectorizer, "vectorizer.pkl")

print("Model trained successfully")
