import joblib
import os
from collections import Counter
import time
import numpy as np
from urllib.parse import urlparse

# When imported as part of the ml_service package (recommended)
from .preprocessing import clean_text
from .predict_content import predict_multiple_texts
from .explain import get_credibility_explanation, generate_lime_word_importance
from .safety_logger import (
    log_analysis_start,
    log_score_calculation,
    log_bias_adjustment,
    log_error,
)


# Free/unverified platforms that receive a calibrated penalty
FREE_PLATFORMS = {
    "blogspot.com",
    "wordpress.com",
    "medium.com",
    "tumblr.com",
    "substack.com",
}

# Whitelisted high-reputation domains that get a calibrated boost
TRUSTED_DOMAINS = {
    "mathrubhumi.com",
    "manoramaonline.com",
    "manorama.com",
    "asianetnews.com",
    "deshabhimani.com",
    "thehindu.com",
    "indianexpress.com",
    "timesofindia.indiatimes.com",
    "ndtv.com",
    "bbc.com",
    "theguardian.com",
    "reuters.com",
    "apnews.com",
}


def generate_friendly_summary(score, domain=None, language="en"):
    """
    Generate a human-friendly AI verification summary in English.
    
    Args:
        score: Final credibility score on a 0-100 scale
        domain: Optional domain string for the source
        language: Reserved for future use (currently only "en" supported)
    
    Returns:
        A short, reader-friendly explanation string.
    """
    try:
        score_value = float(score)
    except (TypeError, ValueError):
        score_value = 0.0

    # Fallback label if we don't have a clean domain
    domain_label = domain or "this source"

    # For now we always return English text.
    if score_value > 80:
        return (
            f"This news is highly reliable because it comes from {domain_label}, "
            "a verified news organization. Our AI found that the reporting is professional, "
            "uses a calm tone, and follows standard journalistic patterns."
        )
    elif 50 <= score_value <= 80:
        return (
            "This source has a decent reputation, but the AI found some mixed signals in the writing style. "
            "It is likely credible but always good to cross-check with other major outlets."
        )
    else:
        return (
            "Warning: This content uses sensational language or comes from an unverified source. "
            "The writing style matches patterns often found in unreliable or clickbait news."
        )


def aggregate_source(contents, url=None):
    """
    Aggregate credibility scores from multiple articles from a single source
    
    Args:
        contents: list of text articles/posts from a single source
        url: optional source URL
    
    Returns:
        dict with credibility_score and detailed explanation
    """
    start_time = time.time()
    
    # Determine source type for logging
    source_type = "unknown"
    if url:
        if 'youtube.com' in url.lower():
            source_type = "youtube"
        elif 'facebook.com' in url.lower():
            source_type = "facebook"
        elif 'instagram.com' in url.lower():
            source_type = "instagram"
        elif any(platform in url.lower() for platform in ['blogspot.com', 'wordpress.com']):
            source_type = "blog"
        else:
            source_type = "news"
    
    log_analysis_start(url or "unknown", len(contents) if contents else 0, source_type)
    
    if not contents:
        log_error("NO_CONTENT", "No content provided", url or "unknown")
        # No content at all – explicitly mark as low trust instead of hard-coding 15%
        return {
            "credibility_score": 0.0,
            "trust_level": "Low",
            "explanation": {
                "warning": "No content could be fetched from this source. Unable to assess credibility.",
                "articles_analyzed": 0,
                "language_distribution": {},
                "confidence_level": "Low",
                "std_deviation": 0.0,
                "credibility_indicators": {
                    "sensational_content_score": 0.0,
                    "excessive_punctuation_score": 0.0,
                    "all_caps_score": 0.0
                },
                "bias_adjustment_applied": False,
                "confidence_note": "No textual content available for analysis",
                "source_url": url
            },
            "total_articles": 0
        }
    
    # Filter valid contents
    valid_contents = [
        text for text in contents
        if text and isinstance(text, str) and len(text.strip()) > 10
    ]
    
    if not valid_contents:
        log_error("NO_VALID_CONTENT", "No valid textual content after filtering", url or "unknown")
        return {
            "credibility_score": 0.0,
            "trust_level": "Low",
            "explanation": {
                "warning": "Fetched data did not contain enough readable text for analysis.",
                "articles_analyzed": 0,
                "language_distribution": {},
                "confidence_level": "Low",
                "std_deviation": 0.0,
                "credibility_indicators": {
                    "sensational_content_score": 0.0,
                    "excessive_punctuation_score": 0.0,
                    "all_caps_score": 0.0
                },
                "bias_adjustment_applied": False,
                "confidence_note": "No suitable text segments found for this source",
                "source_url": url
            },
            "total_articles": 0
        }
    
    # Track if we are below the recommended minimum article count
    insufficient_articles = len(valid_contents) < 5
    
    # Limit to first 20 valid articles if more available
    if len(valid_contents) > 20:
        valid_contents = valid_contents[:20]
        print(f"Using first {len(valid_contents)} valid articles for analysis.")
    
    # Use the new multiple text prediction function
    prediction_results = predict_multiple_texts(valid_contents)
    
    # Extract key metrics
    avg_credibility_score = prediction_results["avg_credibility_score"]
    avg_fake_probability = prediction_results["avg_fake_probability"]
    total_texts = prediction_results["total_texts"]
    language_distribution = prediction_results["language_distribution"]
    avg_indicators = prediction_results["avg_credibility_indicators"]
    
    # Calculate standard deviation for confidence assessment
    fake_probs = [r['prob_fake'] for r in prediction_results.get("detailed_results", [])]
    std_deviation = np.std(fake_probs) if len(fake_probs) > 1 else 0
    
    # Apply Indian news bias reduction
    real_articles = sum(1 for r in prediction_results.get("detailed_results", []) if r['prob_fake'] < 0.4)
    real_percentage = real_articles / total_texts if total_texts > 0 else 0
    
    # Apply bias adjustment if needed
    bias_adjustment = 0
    if real_percentage > 0.7:  # More than 70% articles classified as real
        bias_adjustment = 0.05  # +5% credibility
    
    # Determine if this is a trusted/high-reputation domain
    is_trusted_domain = False
    trusted_boost = 0.0
    domain = None
    is_free_blog = False
    if url:
        try:
            domain = urlparse(url).netloc.lower()
            for trusted in TRUSTED_DOMAINS:
                if domain == trusted or domain.endswith("." + trusted):
                    is_trusted_domain = True
                    trusted_boost = 0.20  # +20% credibility for trusted outlets
                    break
            for free_platform in FREE_PLATFORMS:
                if free_platform in domain or domain.endswith("." + free_platform):
                    is_free_blog = True
                    break
        except Exception:
            domain = None

    # Apply final credibility adjustment with calibration, taking domain trust into account
    final_score = _apply_credibility_adjustment(
        avg_credibility_score,
        avg_indicators,
        avg_fake_probability,
        std_deviation,
        is_trusted=is_trusted_domain,
    )

    # Apply bias adjustment
    final_score = min(0.90, final_score + bias_adjustment)  # Base cap before domain boost

    # Final score is capped at 100% (1.0 on 0-1 scale) after domain boost
    final_score = min(1.0, final_score + trusted_boost)

    # Unverified Platform penalty: -20% for free blogs (blogspot, wordpress, etc.)
    unverified_penalty = 0.0
    factual_recovery = 0.0
    if is_free_blog:
        unverified_penalty = 0.20  # -20% Unverified Platform penalty
        final_score = max(0.0, final_score - unverified_penalty)
        # If content is highly factual and matches news patterns, allow score recovery
        is_highly_factual = (
            real_percentage > 0.7
            and avg_indicators.get("sensational_score", 1.0) < 0.3
            and avg_indicators.get("punctuation_score", 1.0) < 0.3
            and avg_indicators.get("caps_score", 1.0) < 0.3
        )
        if is_highly_factual:
            factual_recovery = 0.10  # +10% recovery for factual content
            final_score = min(1.0, final_score + factual_recovery)
    
    # Log score calculation details
    log_score_calculation(avg_fake_probability, std_deviation, avg_credibility_score, final_score)
    log_bias_adjustment(bias_adjustment > 0, bias_adjustment)
    
    # Determine confidence level (may be downgraded below)
    if std_deviation < 0.1:
        confidence_level = "High"
    elif std_deviation < 0.2:
        confidence_level = "Medium"
    else:
        confidence_level = "Low"
    
    # Downgrade confidence if we had fewer than 5 valid contents
    if insufficient_articles:
        confidence_level = "Low"
        confidence_note = "Insufficient articles analyzed (< 5). Results may be less reliable."
    else:
        if std_deviation > 0.25:
            confidence_note = "Inconsistent credibility patterns detected"
        else:
            confidence_note = "Consistent credibility patterns across articles"
    
    # Map final numeric score to a trust level for the UI
    final_score_percent = final_score * 100
    if final_score_percent >= 75:
        trust_level = "High"
    elif final_score_percent >= 50:
        trust_level = "Medium"
    else:
        trust_level = "Low"

    # Generate a human-friendly English summary for the UI
    friendly_summary = generate_friendly_summary(final_score_percent, domain=domain, language="en")
    
    # Create structured explanation
    explanation = {
        "articles_analyzed": total_texts,
        "language_distribution": language_distribution,
        "avg_fake_probability": round(avg_fake_probability, 3),
        "std_deviation": round(std_deviation, 3),
        "confidence_level": confidence_level,
        "credibility_indicators": {
            "sensational_content_score": round(avg_indicators['sensational_score'], 3),
            "excessive_punctuation_score": round(avg_indicators['punctuation_score'], 3),
            "all_caps_score": round(avg_indicators['caps_score'], 3)
        },
        "bias_adjustment_applied": bias_adjustment > 0,
        "unverified_platform_penalty_applied": is_free_blog,
        "factual_content_recovery_applied": factual_recovery > 0,
        "confidence_note": confidence_note,
        "source_url": url,
        "friendly_summary": friendly_summary,
    }

    # LIME-based word importance using a representative sample of content
    word_analysis = None
    try:
        if valid_contents:
            sample_text = " ".join(valid_contents[:3])
            word_analysis = generate_lime_word_importance(sample_text, preferred_language="auto", num_features=5)
    except Exception:
        word_analysis = None

    result = {
        "credibility_score": round(final_score_percent, 1),  # Convert to 0-100 scale
        "trust_level": trust_level,
        "is_free_blog": is_free_blog,
        "explanation": explanation,
        "detailed_results": prediction_results.get("detailed_results", [])[:5],  # Include first 5 detailed results
        "friendly_summary": friendly_summary,
    }

    if word_analysis:
        result["word_analysis"] = word_analysis

    return result

def _apply_credibility_adjustment(base_score, indicators, avg_fake_prob, std_dev=None, is_trusted=False):
    """
    Apply final credibility score adjustment with improved calibration
    
    Args:
        base_score: Base credibility score from ML model
        indicators: Dictionary with credibility indicator scores
        avg_fake_prob: Average fake probability across articles
        std_dev: Standard deviation of fake probabilities
    
    Returns:
        Adjusted credibility score (0-1 scale)
    """
    # Log raw values for debugging
    print(f"🔍 DEBUG - Raw avg_fake_probability: {avg_fake_prob:.3f}")
    
    # Raw score calculation
    raw_score = 1.0 - avg_fake_prob
    print(f"🔍 DEBUG - Raw credibility (1 - avg_fake_prob): {raw_score:.3f}")

    # For trusted, verified domains we start from a higher base
    if is_trusted:
        raw_score = max(raw_score, 0.80)  # High base credibility for outlets like Guardian/Reuters
        print(f"🔍 DEBUG - Trusted domain base adjusted to: {raw_score:.3f}")
    
    # NEW CALIBRATION: Use linear transformation for explainability
    calibrated_score = (raw_score)  # Linear: (1 - avg_fake_prob)
    print(f"🔍 DEBUG - Calibrated score (linear): {calibrated_score:.3f}")
    
    # Apply sensational content penalties
    penalty_scale = 0.5 if is_trusted else 1.0
    sensational_penalty = indicators['sensational_score'] * 0.1 * penalty_scale
    punctuation_penalty = indicators['punctuation_score'] * 0.05 * penalty_scale
    caps_penalty = indicators['caps_score'] * 0.05 * penalty_scale
    
    total_penalty = sensational_penalty + punctuation_penalty + caps_penalty
    final_score = calibrated_score - total_penalty
    
    # Remove hard lower clamp temporarily for testing
    # Allow full 0-100 range
    final_score = max(0.0, final_score)  # Only prevent negative scores
    
    print(f"🔍 DEBUG - Final score after penalties: {final_score:.3f}")
    
    return final_score

def _get_recommendation(credibility_score, indicators):
    """
    Generate recommendation based on credibility score and indicators
    
    Args:
        credibility_score: Final credibility score (0-1)
        indicators: Dictionary with credibility indicator scores
    
    Returns:
        Recommendation string
    """
    if credibility_score >= 0.8:
        return "Highly credible source with minimal sensational content"
    elif credibility_score >= 0.6:
        return "Moderately credible source with some sensational elements"
    elif credibility_score >= 0.4:
        return "Questionable source with significant sensational content"
    else:
        return "Low credibility source with high sensational content"

# Example usage
if __name__ == "__main__":
    # Sample list of contents from a source
    sample_contents = [
        "ഇന്ത്യയിലെ പുതിയ വാർത്തകളിൽ പുതിയ നിയമം...",
        "അസത്യ വാർത്ത: കളർ ചേഞ്ച് ചെയ്യുന്ന പുതിയ ടെക്...",
        "കേരളത്തിൽ മഴ ശക്തമായ സാധ്യത..."
    ]
    
    result = aggregate_source(sample_contents)
    print(result)

