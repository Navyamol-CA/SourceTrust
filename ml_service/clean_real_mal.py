import pandas as pd

df = pd.read_csv("data/raw/real_mal.csv")

print("Original Real Shape:", df.shape)
print("Columns Found:", df.columns)

# Rename first column → text
if "text" not in df.columns:
    df.rename(columns={df.columns[0]: "text"}, inplace=True)

# Add label if missing
df["label"] = 1

df = df[["text", "label"]]

df = df.dropna(subset=["text"])
df = df[df["text"].astype(str).str.strip() != ""]

df["label"] = 1

df = df.drop_duplicates(subset=["text"])

df.to_csv("data/raw/real_mal_clean.csv", index=False)

print("✅ Real Clean Saved:", df.shape)
