from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys
import logging
from pathlib import Path

# Ensure project root is on sys.path so the ml_service package can be imported
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Import ML components from the ml_service package
from ml_service.predict_content import predict_content, predict_multiple_texts
from ml_service.scraper import fetch_posts_from_url
from ml_service.source_aggregation import aggregate_source

# Initialize Flask app
app = Flask(__name__)

# Enable CORS for all routes
CORS(app, origins=["http://localhost:3000", "http://127.0.0.1:3000"])

# Configure logging
logging.basicConfig(level=logging.INFO, handlers=[
    logging.FileHandler('app.log', encoding='utf-8'),
    logging.StreamHandler()
])
logger = logging.getLogger(__name__)

# Global variables for models (loaded once at startup)
models_loaded = False

def load_models():
    """Load ML models once at startup"""
    global models_loaded
    try:
        # Initialize predictor to load models
        from ml_service.predict_content import LanguageSpecificPredictor
        predictor = LanguageSpecificPredictor()
        models_loaded = True
        logger.info("All ML models loaded successfully")
        return True
    except Exception as e:
        logger.error(f"Failed to load models: {e}")
        return False

@app.route('/health', methods=['GET'])
def health_check():
    """Simple health check endpoint - no ML logic"""
    return jsonify({"status": "ok"}), 200

@app.route('/predict', methods=['POST'])
def predict_single():
    """Single text prediction endpoint"""
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({"error": "Missing 'text' field"}), 400
        
        text = data['text']
        if not text or not isinstance(text, str):
            return jsonify({"error": "Invalid text provided"}), 400
        
        # Get prediction
        result = predict_content(text)
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        return jsonify({"error": "Prediction failed"}), 500

@app.route('/analyze', methods=['POST'])
def analyze_url():
    """URL credibility analysis endpoint"""
    try:
        data = request.get_json()
        if not data or 'url' not in data:
            return jsonify({"error": "Missing 'url' field"}), 400
        
        url = data['url']
        max_posts = data.get('max_posts', 20)
        
        if not url or not isinstance(url, str):
            return jsonify({"error": "Invalid URL provided"}), 400
        
        # Fetch content from URL
        logger.info(f"Analyzing URL: {url}")
        contents = fetch_posts_from_url(url, max_posts=max_posts)
        
        if not contents:
            return jsonify({"error": "Failed to fetch content from URL"}), 400
        
        # Aggregate credibility scores
        result = aggregate_source(contents, url)
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"URL analysis error: {e}")
        return jsonify({"error": "URL analysis failed"}), 500

@app.route('/source_score', methods=['POST'])
def source_score():
    """Multi-article credibility scoring endpoint"""
    try:
        data = request.get_json()
        if not data or 'contents' not in data:
            return jsonify({"error": "Missing 'contents' field"}), 400
        
        contents = data['contents']
        url = data.get('url', 'direct_input')
        
        if not contents or not isinstance(contents, list):
            return jsonify({"error": "Invalid contents provided"}), 400
        
        # Aggregate credibility scores
        result = aggregate_source(contents, url)
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Source scoring error: {e}")
        return jsonify({"error": "Source scoring failed"}), 500

@app.route('/compare', methods=['POST'])
def compare_sources():
    """Compare two sources endpoint"""
    try:
        data = request.get_json()
        if not data or 'url1' not in data or 'url2' not in data:
            return jsonify({"error": "Missing 'url1' and 'url2' fields"}), 400
        
        url1 = data['url1']
        url2 = data['url2']
        max_posts = data.get('max_posts', 20)
        
        if not url1 or not url2 or not isinstance(url1, str) or not isinstance(url2, str):
            return jsonify({"error": "Invalid URLs provided"}), 400
        
        # Analyze both sources
        logger.info(f"Comparing sources: {url1} vs {url2}")
        
        contents1 = fetch_posts_from_url(url1, max_posts=max_posts)
        contents2 = fetch_posts_from_url(url2, max_posts=max_posts)
        
        if not contents1 or not contents2:
            return jsonify({"error": "Failed to fetch content from one or both URLs"}), 400
        
        result1 = aggregate_source(contents1, url1)
        result2 = aggregate_source(contents2, url2)
        
        return jsonify({
            "source1": {
                "url": url1,
                "credibility_score": result1["credibility_score"],
                "explanation": result1["explanation"]
            },
            "source2": {
                "url": url2,
                "credibility_score": result2["credibility_score"],
                "explanation": result2["explanation"]
            },
            "winner": url1 if result1["credibility_score"] > result2["credibility_score"] else url2,
            "score_difference": abs(result1["credibility_score"] - result2["credibility_score"])
        })
        
    except Exception as e:
        logger.error(f"Source comparison error: {e}")
        return jsonify({"error": "Source comparison failed"}), 500

@app.route('/analyze_source', methods=['POST'])
def analyze_source():
    """Source-level credibility analysis endpoint"""
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({"error": "URL is required"}), 400
        
        # Import source analyzer
        from ml_service.source_analyzer import SourceAnalyzer
        
        # Create analyzer and run analysis
        analyzer = SourceAnalyzer()
        result = analyzer.analyze_source(url)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Source analysis error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/debug_model_stats', methods=['GET'])
def debug_model_stats():
    """Dataset distribution diagnostic endpoint"""
    try:
        import random
        
        # Generate 20 random test texts
        test_texts = [
            "The government announced new economic policies today.",
            "SHOCKING!!! UNBELIEVABLE DISCOVERY!!! MUST READ!!!",
            "Scientists published research in peer-reviewed journal.",
            "BREAKING NEWS!!! CONSPIRACY REVEALED!!!",
            "Local authorities approved infrastructure projects.",
            "AMAZING discovery changes EVERYTHING!!!",
            "The stock market showed moderate gains.",
            "EXPOSED!!! Government hiding TRUTH!!!",
            "Education ministry announced curriculum changes.",
            "INCREDIBLE proof of corruption!!!",
            "Healthcare system improvements planned.",
            "SHOCKING revelation about climate change!!!",
            "Technology sector reports quarterly earnings.",
            "UNBELIEVABLE findings challenge science!!!",
            "Environmental protection measures implemented.",
            "BREAKING!!! Elite control exposed!!!",
            "Transportation infrastructure upgrade announced.",
            "CONSPIRACY!!! Mainstream media won't cover this!!!",
            "Agricultural sector receives government support.",
            "MUST READ!!! Truth about economy revealed!!!"
        ]
        
        # Get predictions for all test texts
        fake_probs = []
        for text in test_texts:
            result = predict_content(text)
            if result and 'prob_fake' in result:
                fake_probs.append(result['prob_fake'])
        
        if not fake_probs:
            return jsonify({"error": "Failed to get predictions"}), 500
        
        # Calculate statistics
        mean_fake_prob = sum(fake_probs) / len(fake_probs)
        std_dev = (sum((x - mean_fake_prob) ** 2 for x in fake_probs) / len(fake_probs)) ** 0.5
        min_prob = min(fake_probs)
        max_prob = max(fake_probs)
        
        stats = {
            "total_predictions": len(fake_probs),
            "mean_fake_probability": round(mean_fake_prob, 4),
            "std_deviation": round(std_dev, 4),
            "min_fake_probability": round(min_prob, 4),
            "max_fake_probability": round(max_prob, 4),
            "all_fake_probabilities": [round(p, 4) for p in fake_probs],
            "credibility_scores": [round((1 - p) ** 1.5 * 100, 1) for p in fake_probs],
            "mean_credibility_score": round(((1 - mean_fake_prob) ** 1.5) * 100, 1)
        }
        
        return jsonify(stats)
        
    except Exception as e:
        logger.error(f"Debug stats error: {e}")
        return jsonify({"error": str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    # Load models before starting server
    if load_models():
        print("SourceTrust Flask server running on port 5000")
        print("ML models loaded and ready")
        print("Access at: http://localhost:5000")
        print("Available endpoints:")
        print("   POST /predict - Single text prediction")
        print("   POST /analyze_source - Source-level credibility analysis") 
        print("   POST /analyze - URL credibility analysis")
        print("   POST /source_score - Multi-article scoring")
        print("   POST /compare - Source comparison")
        print("   GET  /health - Health check")
        print("   GET  /debug_model_stats - Model distribution diagnostics")
        
        app.run(host='0.0.0.0', port=5000, debug=False)
    else:
        print("Failed to load models. Server not started.")
        sys.exit(1)
