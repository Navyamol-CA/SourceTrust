import pandas as pd

real = pd.read_csv("data/raw/real_english_news.csv")
fake = pd.read_csv("data/raw/fake_final.csv")

real["label"] = 1
fake["label"] = 0

df = pd.concat([real, fake], ignore_index=True)

df = df.sample(frac=1).reset_index(drop=True)

df.to_csv("data/final_train_en.csv", index=False)

print("✅ Final English dataset created:", df.shape)
