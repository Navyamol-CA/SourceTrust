import feedparser
from predict_content import predict_content


def check_source_rss(rss_url, max_posts=20):
    """
    Check RSS feed credibility using the new prediction system
    
    Args:
        rss_url: URL of the RSS feed
        max_posts: Maximum number of posts to analyze
    
    Returns:
        dict with credibility analysis
    """
    try:
        feed = feedparser.parse(rss_url)
        
        results = []
        fake_count = 0
        total_fake_prob = 0
        
        for entry in feed.entries[:max_posts]:
            # Use both title and summary if available
            text = entry.title.strip()
            if hasattr(entry, 'summary') and entry.summary:
                text += " " + entry.summary.strip()
            
            # Get prediction using new system
            pred = predict_content(text)
            
            label = pred["prediction"]
            confidence = pred["confidence"]
            prob_fake = pred["prob_fake"]
            language = pred.get("language", "unknown")
            
            if label == 0:  # Fake
                fake_count += 1
            
            total_fake_prob += prob_fake
            
            results.append({
                "text": text[:200] + "..." if len(text) > 200 else text,  # Truncate for display
                "label": label,
                "confidence": confidence,
                "prob_fake": prob_fake,
                "language": language
            })
        
        total = len(results)
        
        if total == 0:
            return {
                "source": rss_url,
                "total_posts": 0,
                "fake_posts": 0,
                "trust_score": 0,
                "avg_fake_probability": 0,
                "posts": [],
                "error": "No posts found in RSS feed"
            }
        
        # Calculate trust score based on average fake probability
        avg_fake_prob = total_fake_prob / total
        trust_score = round(100 * (1 - avg_fake_prob), 2)
        
        return {
            "source": rss_url,
            "total_posts": total,
            "fake_posts": fake_count,
            "trust_score": trust_score,
            "avg_fake_probability": round(avg_fake_prob, 3),
            "posts": results
        }
        
    except Exception as e:
        return {
            "source": rss_url,
            "total_posts": 0,
            "fake_posts": 0,
            "trust_score": 0,
            "avg_fake_probability": 0,
            "posts": [],
            "error": f"RSS processing failed: {str(e)}"
        }
