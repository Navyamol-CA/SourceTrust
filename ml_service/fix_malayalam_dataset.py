import pandas as pd

# Load your broken dataset
df = pd.read_csv("data/processed/malayalam_final_dataset.csv")

print("Original shape:", df.shape)

# Extract fake and real parts separately
fake_part = df.iloc[:, [0, 1]]
real_part = df.iloc[:, [2, 3]]

# Rename columns correctly
fake_part.columns = ["text", "label"]
real_part.columns = ["text", "label"]

# Merge vertically (stack rows)
final_df = pd.concat([fake_part, real_part], ignore_index=True)

# Convert labels to int
final_df["label"] = final_df["label"].astype(int)

# Shuffle dataset
final_df = final_df.sample(frac=1).reset_index(drop=True)

# Save clean dataset
final_df.to_csv("malayalam_clean_dataset.csv", index=False)

print("✅ Fixed dataset saved as malayalam_clean_dataset.csv")
print(final_df["label"].value_counts())
