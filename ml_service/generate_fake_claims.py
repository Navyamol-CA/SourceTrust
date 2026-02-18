import pandas as pd
import random

# Themes of viral Indian misinformation
topics = [
    "RBI", "UPI", "Aadhaar", "PAN", "Income Tax",
    "Petrol Prices", "Railways", "SIM Cards",
    "Kerala Government", "Free Ration", "Electricity Bill",
    "COVID Variant", "New Virus", "School Holidays",
    "WhatsApp Update", "ATM Rules", "Bank Accounts",
    "Herbal Cure", "Cancer Remedy", "Diabetes Cure",
    "Gold Policy", "New Law", "Digital Currency"
]

actions = [
    "is planning to introduce",
    "may soon announce",
    "is going to ban",
    "will make mandatory",
    "is preparing to launch",
    "will start charging fees for",
    "will freeze accounts without",
    "will give free benefits under",
    "will cancel all loans related to",
    "will stop printing"
]

objects = [
    "a new ₹5000 currency note",
    "tax on UPI payments above ₹2000",
    "mandatory Aadhaar linking for WhatsApp",
    "free laptops for all students",
    "free healthcare cards for citizens",
    "ban on vehicles older than 10 years",
    "limit ATM withdrawals to ₹1000 per day",
    "free railway travel for senior citizens",
    "a nationwide lockdown next week",
    "a herbal cure that permanently reverses diabetes",
    "turmeric treatment that prevents cancer fully",
    "new rule requiring PAN for grocery shopping",
    "new digital-only currency replacing cash",
    "government seizure of unused gold from homes"
]

# Generate realistic fake claims
fake_claims = []

while len(fake_claims) < 150:
    claim = f"{random.choice(topics)} {random.choice(actions)} {random.choice(objects)}"
    fake_claims.append(claim)

# Remove duplicates
fake_claims = list(set(fake_claims))

# Ensure exactly 150
fake_claims = fake_claims[:150]

# Save to CSV
df = pd.DataFrame({
    "text": fake_claims,
    "label": 0
})

df.to_csv("data/raw/fake_generated_150.csv", index=False)

print("Saved: data/raw/fake_generated_150.csv")
print("Total generated fake claims:", len(df))
