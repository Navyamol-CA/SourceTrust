import feedparser
import pandas as pd

# List of fake news / fact-check RSS feeds
FAKE_RSS_FEEDS = [
    "https://www.boomlive.in/fact-check/feed/",
    "https://www.altnews.in/feed/",
    "https://factly.in/feed/",
    "https://www.indiatoday.in/rss/1206577"
]

fake_data = []

for feed_url in FAKE_RSS_FEEDS:
    feed = feedparser.parse(feed_url)
    for entry in feed.entries:
        claim = entry.title.strip()
        if len(claim) > 20:  # ignore very short titles
            fake_data.append(claim)

# Remove duplicates
fake_data = list(set(fake_data))

# Convert to DataFrame
df_fake = pd.DataFrame({
    "text": fake_data,
    "label": 0
})

print("Total fake claims collected:", len(df_fake))
df_fake.to_csv("data/raw/fake_claims_expanded.csv", index=False)
