import re
from urllib.parse import urlparse
from pathlib import Path

import joblib
from lime.lime_text import LimeTextExplainer

from .preprocessing import clean_text, detect_language
from .feature_extraction import load_vectorizer


# Paths and caches for LIME explainers and models
MODELS_DIR = Path(__file__).resolve().parent.parent / "models"
_model_cache = {}
_vectorizer_cache = {}
_lime_explainers = {}

def get_credibility_explanation(url, text_content, ml_score, predictions):
    """
    Generate explainable AI insights for credibility assessment
    Returns: {
        "explanations": [list of explanation strings],
        "rule_adjustments": float,
        "final_score": float,
        "trust_level": "High" | "Medium" | "Low"
    }
    """
    explanations = []
    rule_adjustments = 0
    
    # URL-based rules
    if url:
        url_analysis = analyze_url_credibility(url)
        explanations.extend(url_analysis["explanations"])
        rule_adjustments += url_analysis["score_adjustment"]
    
    # Content-based rules
    if text_content:
        content_analysis = analyze_content_credibility(text_content)
        explanations.extend(content_analysis["explanations"])
        rule_adjustments += content_analysis["score_adjustment"]
    
    # Prediction consistency analysis
    if predictions:
        consistency_analysis = analyze_prediction_consistency(predictions)
        explanations.extend(consistency_analysis["explanations"])
        rule_adjustments += consistency_analysis["score_adjustment"]
    
    # Calculate final score
    final_score = max(0, min(100, ml_score + rule_adjustments))
    
    # Determine trust level
    if final_score >= 75:
        trust_level = "High"
    elif final_score >= 50:
        trust_level = "Medium"
    else:
        trust_level = "Low"
    
    return {
        "explanations": explanations,
        "rule_adjustments": round(rule_adjustments, 2),
        "final_score": round(final_score, 2),
        "trust_level": trust_level
    }

def analyze_url_credibility(url):
    """
    Analyze URL for credibility indicators
    """
    explanations = []
    score_adjustment = 0
    
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        # Check for suspicious URL patterns
        if len(domain) > 30:
            explanations.append("⚠️ Very long domain name detected")
            score_adjustment -= 5
        
        # Check for random character patterns
        if re.search(r'[a-z0-9]{8,}', domain):
            explanations.append("⚠️ URL contains random character patterns")
            score_adjustment -= 8
        
        # Check for suspicious TLDs
        suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.biz']
        if any(domain.endswith(tld) for tld in suspicious_tlds):
            explanations.append("⚠️ Uses suspicious top-level domain")
            score_adjustment -= 10
        
        # Check for HTTPS
        if not url.startswith('https://'):
            explanations.append("⚠️ Not using secure HTTPS connection")
            score_adjustment -= 3
        
        # Bonus for reputable domains
        reputable_domains = [
            'bbc.com', 'cnn.com', 'reuters.com', 'ap.org', 'npr.org',
            'wsj.com', 'nytimes.com', 'washingtonpost.com', 'theguardian.com'
        ]
        if any(rep in domain for rep in reputable_domains):
            explanations.append("✅ Recognized reputable news domain")
            score_adjustment += 10
            
    except Exception as e:
        explanations.append("⚠️ Could not analyze URL structure")
    
    return {"explanations": explanations, "score_adjustment": score_adjustment}

def analyze_content_credibility(text):
    """
    Analyze text content for credibility indicators
    """
    explanations = []
    score_adjustment = 0
    text_lower = text.lower()
    
    # Clickbait indicators
    clickbait_words = [
        'shocking', 'unbelievable', 'mind-blowing', 'you won\'t believe',
        'breaking', 'urgent', 'must see', 'incredible', 'amazing',
        'miracle', 'secret revealed', 'hidden truth'
    ]
    
    clickbait_count = sum(1 for word in clickbait_words if word in text_lower)
    if clickbait_count >= 3:
        explanations.append("⚠️ High clickbait language detected")
        score_adjustment -= 15
    elif clickbait_count >= 1:
        explanations.append("⚠️ Some clickbait language detected")
        score_adjustment -= 5
    
    # Sensationalism indicators
    sensational_words = [
        'explosive', 'bombshell', 'scandal', 'outrageous', 'horrifying',
        'devastating', 'catastrophic', 'nightmare', 'disaster'
    ]
    
    sensational_count = sum(1 for word in sensational_words if word in text_lower)
    if sensational_count >= 2:
        explanations.append("⚠️ Sensational language detected")
        score_adjustment -= 10
    
    # Credibility indicators
    credibility_words = [
        'according to', 'reported', 'stated', 'announced', 'confirmed',
        'sources say', 'official', 'spokesperson', 'expert', 'research'
    ]
    
    credibility_count = sum(1 for word in credibility_words if word in text_lower)
    if credibility_count >= 3:
        explanations.append("✅ Contains attribution and sourcing language")
        score_adjustment += 8
    
    # Check for excessive capitalization
    uppercase_ratio = sum(1 for c in text if c.isupper()) / len(text) if text else 0
    if uppercase_ratio > 0.15:
        explanations.append("⚠️ Excessive capitalization detected")
        score_adjustment -= 5
    
    # Check text length (very short content might be suspicious)
    word_count = len(text.split())
    if word_count < 20:
        explanations.append("⚠️ Very short content")
        score_adjustment -= 3
    elif word_count > 100:
        explanations.append("✅ Substantial content length")
        score_adjustment += 2
    
    return {"explanations": explanations, "score_adjustment": score_adjustment}

def analyze_prediction_consistency(predictions):
    """
    Analyze consistency of predictions across multiple content pieces
    """
    explanations = []
    score_adjustment = 0
    
    if not predictions:
        return {"explanations": explanations, "score_adjustment": score_adjustment}
    
    # Calculate consistency
    real_count = predictions.count(1)
    fake_count = predictions.count(0)
    total = len(predictions)
    
    consistency_ratio = max(real_count, fake_count) / total
    
    if consistency_ratio >= 0.8:
        explanations.append("✅ High consistency in content patterns")
        score_adjustment += 5
    elif consistency_ratio <= 0.5:
        explanations.append("⚠️ Mixed content patterns detected")
        score_adjustment -= 3
    
    # Volume bonus
    if total >= 10:
        explanations.append(f"✅ Analyzed {total} content pieces for comprehensive assessment")
        score_adjustment += 3
    elif total >= 5:
        explanations.append(f"✅ Analyzed {total} content pieces")
        score_adjustment += 1
    
    return {"explanations": explanations, "score_adjustment": score_adjustment}

def generate_feature_explanation(model, vectorizer, text):
    """
    Generate feature-based explanation for Logistic Regression models
    """
    try:
        if not hasattr(model, 'coef_'):
            return ["Feature-level explanation not available for this model type"]
        
        # Get feature names and coefficients
        feature_names = vectorizer.get_feature_names_out()
        coefficients = model.coef_[0]
        
        # Transform text
        cleaned_text = text.lower()
        X = vectorizer.transform([cleaned_text])
        
        # Get non-zero features
        feature_indices = X.indices
        feature_values = X.data
        
        explanations = []
        
        # Find most influential features
        for idx, val in zip(feature_indices, feature_values):
            if idx < len(feature_names):
                feature_name = feature_names[idx]
                coefficient = coefficients[idx]
                
                if abs(coefficient) > 0.1:  # Threshold for significance
                    if coefficient > 0:
                        explanations.append(f"✅ Word '{feature_name}' suggests credibility")
                    else:
                        explanations.append(f"⚠️ Word '{feature_name}' suggests unreliability")
        
        return explanations[:5]  # Return top 5 explanations
        
    except Exception as e:
        return [f"Feature explanation failed: {str(e)}"]


def _get_language_model(language: str):
    """
    Load and cache the underlying sklearn model + vectorizer for a language.
    """
    # Normalize language key
    lang = "ml" if language == "ml" else "en"

    if lang not in _model_cache or lang not in _vectorizer_cache:
        if lang == "ml":
            model_path = MODELS_DIR / "model_mal.pkl"
        else:
            model_path = MODELS_DIR / "model_en.pkl"

        model = joblib.load(model_path)
        vectorizer = load_vectorizer(lang)

        _model_cache[lang] = model
        _vectorizer_cache[lang] = vectorizer

    return _model_cache[lang], _vectorizer_cache[lang]


def _get_lime_explainer(language: str) -> LimeTextExplainer:
    """
    Get or create a LIME text explainer for the given language.
    """
    lang = "ml" if language == "ml" else "en"
    if lang not in _lime_explainers:
        # Class 0 = Fake, Class 1 = Real
        _lime_explainers[lang] = LimeTextExplainer(class_names=["Fake", "Real"])
    return _lime_explainers[lang]


def generate_lime_word_importance(text: str, preferred_language: str = "auto", num_features: int = 5):
    """
    Use LIME to generate word-level importance scores.

    Returns:
        {
          "positive": [words supporting Real],
          "negative": [words suggesting Fake],
          "language": "en" | "ml" | "unknown",
          "error": optional error message
        }
    """
    if not text or not isinstance(text, str):
        return {"positive": [], "negative": [], "language": "unknown"}

    # Decide language
    if preferred_language == "auto":
        lang = detect_language(text)
    else:
        lang = preferred_language

    if lang not in ("en", "ml"):
        lang = "en"

    try:
        model, vectorizer = _get_language_model(lang)
        explainer = _get_lime_explainer(lang)

        # Prediction function expected by LIME
        def _predict_proba(texts):
            cleaned = [clean_text(t, remove_stopwords=False, language=lang) for t in texts]
            X = vectorizer.transform(cleaned)
            return model.predict_proba(X)

        # Explain for the "Real" class (index 1)
        exp = explainer.explain_instance(
            text,
            _predict_proba,
            labels=[0, 1],
            num_features=num_features * 2,
        )

        contribs = exp.as_list(label=1)  # contributions towards "Real"

        positive = [w for (w, weight) in contribs if weight > 0][:num_features]
        negative = [w for (w, weight) in contribs if weight < 0][:num_features]

        # Clean up token formatting
        def _clean_token(t: str) -> str:
            return t.strip().strip("'\"")

        positive = [_clean_token(w) for w in positive]
        negative = [_clean_token(w) for w in negative]

        return {"positive": positive, "negative": negative, "language": lang}

    except Exception as e:
        return {
            "positive": [],
            "negative": [],
            "language": lang,
            "error": str(e),
        }
