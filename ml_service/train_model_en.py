import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report

# Load dataset
df = pd.read_csv("data/processed/final_train_en.csv")

X = df["text"]
y = df["label"]

# Split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Vectorizer
vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# Model
model = LogisticRegression()
model.fit(X_train_vec, y_train)

# Evaluation
y_pred = model.predict(X_test_vec)
print("\n✅ English Model Evaluation:\n")
print(classification_report(y_test, y_pred))

# Save model + vectorizer
joblib.dump(model, "ml_service/model_en.pkl")
joblib.dump(vectorizer, "ml_service/tfidf_en.pkl")

print("\n✅ English model saved successfully!")
from sklearn.metrics import confusion_matrix

print(confusion_matrix(y_test, y_pred))

