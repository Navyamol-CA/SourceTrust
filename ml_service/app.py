from flask import Flask, request, jsonify
from flask_cors import CORS
from source_trust import check_source_rss
from social_checker import check_social_posts



try:
    from predict import predict_content
    from source_aggregation import aggregate_source
    from scraper import fetch_posts_from_url
except ImportError:
    from ml_service.predict import predict_content
    from ml_service.source_aggregation import aggregate_source
    from ml_service.scraper import fetch_posts_from_url

app = Flask(__name__)
CORS(app)

# -------------------------------
# Endpoint 1: Predict single content
# -------------------------------
@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    
    if not text:
        return jsonify({"error": "No text provided"}), 400
    
    result = predict_content(text)
    return jsonify(result)


# -------------------------------
# Endpoint 2: Aggregate source
# -------------------------------
@app.route("/source_score", methods=["POST"])
def source_score():
    data = request.get_json(silent=True) or {}
    contents = data.get("contents", [])
    
    if not contents or not isinstance(contents, list):
        return jsonify({"error": "Provide a list of contents"}), 400
    
    result = aggregate_source(contents)
    return jsonify(result)


# -------------------------------
# Endpoint 3: Source URL (scrape + aggregate)
# -------------------------------
@app.route("/source_url", methods=["POST"])
def source_url():
    data = request.get_json(silent=True) or {}
    url = data.get("url", "")
    max_posts = data.get("max_posts", 20)

    if not url or not isinstance(url, str):
        return jsonify({"error": "No URL provided"}), 400

    try:
        try:
            max_posts = int(max_posts)
        except (TypeError, ValueError):
            max_posts = 20
        if max_posts <= 0:
            max_posts = 20

        posts = fetch_posts_from_url(url, max_posts=max_posts)
        if not posts:
            return jsonify({"error": "No posts found from the URL"}), 400

        result = aggregate_source(posts)
        result["fetched_posts"] = len(posts)
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": f"Failed to process URL: {e}"}), 500



@app.route("/rss_score", methods=["POST"])
def rss_score():
    data = request.get_json(silent=True) or {}
    rss_url = data.get("rss_url", "")
    max_posts = data.get("max_posts", 20)

    if not rss_url:
        return jsonify({"error": "No RSS URL provided"}), 400

    try:
        result = check_source_rss(rss_url, max_posts=max_posts)
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": f"RSS processing failed: {e}"}), 500




from social_checker import check_social_posts


@app.route("/social_score", methods=["POST"])
def social_score():
    data = request.get_json(silent=True) or {}
    posts = data.get("posts", [])

    if not posts or not isinstance(posts, list):
        return jsonify({"error": "Provide a list of posts"}), 400

    result = check_social_posts(posts)
    return jsonify(result)




@app.route("/compare", methods=["POST"])
def compare_sources():
    data = request.get_json(silent=True) or {}

    url1 = data.get("url1", "")
    url2 = data.get("url2", "")

    if not url1 or not url2:
        return jsonify({"error": "Provide two source URLs"}), 400

    try:
        posts1 = fetch_posts_from_url(url1, max_posts=20)
        posts2 = fetch_posts_from_url(url2, max_posts=20)

        if not posts1 or not posts2:
            return jsonify({"error": "Could not fetch posts from both sources"}), 400

        result1 = aggregate_source(posts1)
        result2 = aggregate_source(posts2)

        score1 = result1["credibility_score"]
        score2 = result2["credibility_score"]

        winner = "url1" if score1 > score2 else "url2"

        return jsonify({
            "url1": url1,
            "url2": url2,
            "url1_score": result1,
            "url2_score": result2,
            "winner": winner
        })

    except Exception as e:
        return jsonify({"error": f"Comparison failed: {e}"}), 500




# -------------------------------
# Run the app
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)
