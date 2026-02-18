import pandas as pd

manual = pd.read_csv("data/raw/fake_indian_claims.csv")
rss = pd.read_csv("data/raw/fake_claims_expanded.csv")
generated = pd.read_csv("data/raw/fake_generated_150.csv")

# Combine
df_all = pd.concat([manual, rss, generated], ignore_index=True)

# Remove duplicates
df_all = df_all.drop_duplicates(subset="text")

# Shuffle
df_all = df_all.sample(frac=1).reset_index(drop=True)

print("TOTAL FINAL FAKE CLAIMS:", len(df_all))

df_all.to_csv("data/raw/fake_final.csv", index=False)
print("Saved: data/raw/fake_final.csv")
