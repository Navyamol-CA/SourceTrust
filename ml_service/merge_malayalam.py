import pandas as pd

# Load datasets
real = pd.read_csv("data/raw/real_mal_clean.csv")
fake = pd.read_csv("data/raw/fake_mal_clean.csv")

# Rename column if needed
if "headline" in real.columns:
    real = real.rename(columns={"headline": "text"})
if "headline" in fake.columns:
    fake = fake.rename(columns={"headline": "text"})

# Keep only text column
real = real[["text"]]
fake = fake[["text"]]

# Add labels
real["label"] = 1
fake["label"] = 0

# Drop empty rows
real = real.dropna(subset=["text"])
fake = fake.dropna(subset=["text"])

# Merge + shuffle
df = pd.concat([real, fake], ignore_index=True)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# Save final dataset
df.to_csv("data/processed/final_train_mal.csv", index=False)

print("✅ Final Malayalam dataset created:", df.shape)
print(df["label"].value_counts())
