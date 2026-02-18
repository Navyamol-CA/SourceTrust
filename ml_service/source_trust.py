import feedparser
from predict import predict_news


def check_source_rss(rss_url, max_posts=20):
    feed = feedparser.parse(rss_url)

    results = []
    fake_count = 0

    for entry in feed.entries[:max_posts]:
        headline = entry.title.strip()

        pred = predict_news(headline)

        label = pred["label"]
        confidence = pred["confidence"]

        if label == 0:
            fake_count += 1

        results.append({
            "text": headline,
            "label": label,
            "confidence": confidence
        })

    total = len(results)

    trust_score = round(100 * (1 - fake_count / total), 2)

    return {
        "source": rss_url,
        "total_posts": total,
        "fake_posts": fake_count,
        "trust_score": trust_score,
        "posts": results
    }
