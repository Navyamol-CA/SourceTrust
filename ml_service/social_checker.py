from predict_content import predict_content


def check_social_posts(posts):
    results = []
    fake_count = 0

    for text in posts:
        pred = predict_content(text)

        label = pred["prediction"]
        confidence = pred["confidence"]

        if label == 0:
            fake_count += 1

        results.append({
            "text": text,
            "label": label,
            "confidence": confidence
        })

    total = len(results)
    trust_score = round(100 * (1 - fake_count / total), 2)

    return {
        "total_posts": total,
        "fake_posts": fake_count,
        "trust_score": trust_score,
        "posts": results
    }
