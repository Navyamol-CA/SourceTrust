import pandas as pd

# Load fake dataset
df = pd.read_csv("data/raw/fake_mal.csv")

print("Original Fake Shape:", df.shape)

# Keep only needed columns
df = df[["text", "label"]]

# Drop missing values
df = df.dropna(subset=["text", "label"])

# Remove empty text
df = df[df["text"].astype(str).str.strip() != ""]

# Force label = 0
df["label"] = 0

# Remove duplicates
df = df.drop_duplicates(subset=["text"])

# Save cleaned fake
df.to_csv("data/raw/fake_mal_clean.csv", index=False)

print("✅ Fake Clean Saved:", df.shape)
