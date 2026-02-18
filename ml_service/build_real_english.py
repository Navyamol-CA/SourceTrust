import feedparser
import pandas as pd
import requests
from bs4 import BeautifulSoup
import time

# Trusted English news RSS feeds (India + International)
RSS_FEEDS = [
    "https://www.thehindu.com/news/national/feeder/default.rss",
    "https://indianexpress.com/section/india/feed/",
    "https://feeds.bbci.co.uk/news/world/rss.xml",
    "https://timesofindia.indiatimes.com/rssfeedstopstories.cms",
    "https://www.hindustantimes.com/feeds/rss/topnews/rssfeed.xml"
]

HEADERS = {"User-Agent": "Mozilla/5.0"}

def extract_article_text(url):
    """Fetch full text of an article"""
    try:
        r = requests.get(url, timeout=10, headers=HEADERS)
        soup = BeautifulSoup(r.text, "html.parser")
        paragraphs = soup.find_all("p")
        text = " ".join([p.get_text().strip() for p in paragraphs])
        text = text.replace("\n", " ").strip()
        return text
    except Exception as e:
        return ""

def build_real_dataset(max_articles=500):
    """Build dataset of real news articles"""
    real_data = []
    seen_urls = set()  # avoid duplicates

    for feed_url in RSS_FEEDS:
        print("Reading feed:", feed_url)
        feed = feedparser.parse(feed_url)

        for entry in feed.entries:
            if len(real_data) >= max_articles:
                break

            article_url = entry.link
            if article_url in seen_urls:
                continue  # skip duplicate URL
            seen_urls.add(article_url)

            text = extract_article_text(article_url)
            if len(text.split()) >= 100:  # keep only meaningful articles (>100 words)
                real_data.append({"text": text, "label": 1})
                print(f"Collected {len(real_data)}: {article_url}")

            time.sleep(1)  # polite scraping

        if len(real_data) >= max_articles:
            break

    df = pd.DataFrame(real_data)
    return df

if __name__ == "__main__":
    df = build_real_dataset(max_articles=500)  # increased limit
    print("Total Real Articles Collected:", len(df))
    df.to_csv("data/raw/real_english_news.csv", index=False)
    print("Saved: data/raw/real_english_news.csv")
