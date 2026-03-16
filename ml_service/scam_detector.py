from typing import Dict, List, Tuple

from .predict_content import predict_content
from .explain import generate_lime_word_importance


# Malayalam scam-related keywords / phrases
MALAYALAM_SCAM_KEYWORDS: List[str] = [
    "പണം അടക്കുക",
    "സെക്യൂരിറ്റി ഡിപ്പോസിറ്റ്",
    "രജിസ്ട്രേഷൻ ഫീസ്",
    "അക്കൗണ്ട് നമ്പർ",
    "ലിങ്കിൽ ക്ലിക്ക് ചെയ്യുക",
]

# English scam-related keywords / phrases (simple mirror of the Malayalam set)
ENGLISH_SCAM_KEYWORDS: List[str] = [
    "pay now",
    "security deposit",
    "registration fee",
    "account number",
    "click the link",
    "click here",
]

# Malayalam disaster / emergency alert words
MALAYALAM_DISASTER_KEYWORDS: List[str] = [
    "അടിയന്തിരം",
    "സഹായം വേണം",
    "മരണം",
    "രക്ഷാപ്രവർത്തനം",
]

# English disaster / emergency alert words
ENGLISH_DISASTER_KEYWORDS: List[str] = [
    "emergency",
    "urgent",
    "help needed",
    "need help",
    "death",
    "rescue operation",
    "rescue work",
]


def _normalize_text(text: str) -> str:
    return (text or "").strip().lower()


def _match_keywords(text: str, keywords: List[str]) -> List[str]:
    """
    Simple substring-based keyword matcher (case-insensitive).
    Returns the unique keywords that appear in the text.
    """
    text_norm = _normalize_text(text)
    matched = []
    for kw in keywords:
        if not kw:
            continue
        if kw.lower() in text_norm:
            matched.append(kw)
    # De-duplicate while preserving order
    seen = set()
    result: List[str] = []
    for w in matched:
        if w not in seen:
            seen.add(w)
            result.append(w)
    return result


def detect_scam_and_disaster(text: str) -> Tuple[List[str], List[str]]:
    """
    Detect scam- and disaster-related phrases in English and Malayalam.

    Returns:
        (scam_words, disaster_words)
    """
    scam_words_ml = _match_keywords(text, MALAYALAM_SCAM_KEYWORDS)
    scam_words_en = _match_keywords(text, ENGLISH_SCAM_KEYWORDS)

    disaster_words_ml = _match_keywords(text, MALAYALAM_DISASTER_KEYWORDS)
    disaster_words_en = _match_keywords(text, ENGLISH_DISASTER_KEYWORDS)

    scam_words = scam_words_ml + scam_words_en
    disaster_words = disaster_words_ml + disaster_words_en

    return scam_words, disaster_words


def _classify_risk_level(scam_words: List[str], disaster_words: List[str]) -> str:
    """
    Very simple heuristic risk classifier based on matched keywords.
    """
    if not scam_words:
        return "low"

    # More scam phrases => higher risk
    if len(scam_words) >= 2:
        return "high"

    # Single scam phrase: medium by default
    return "medium"


def _categorize_scam_triggers(scam_words: List[str]) -> List[str]:
    """
    Map matched scam keywords to human-friendly trigger categories.
    """
    triggers = []
    for w in scam_words:
        w_lower = w.lower()
        # Payment-related: pay now, security deposit, registration fee, etc.
        if (
            w in ("പണം അടക്കുക", "സെക്യൂരിറ്റി ഡിപ്പോസിറ്റ്", "രജിസ്ട്രേഷൻ ഫീസ്")
            or "pay now" in w_lower
            or "security deposit" in w_lower
            or "registration fee" in w_lower
        ):
            if "payment requests" not in triggers:
                triggers.append("payment requests")
        # Account number requests
        elif "അക്കൗണ്ട്" in w or "account number" in w_lower:
            if "account number requests" not in triggers:
                triggers.append("account number requests")
        # Suspicious link prompts
        elif "ലിങ്ക്" in w or "click" in w_lower:
            if "suspicious link prompts" not in triggers:
                triggers.append("suspicious link prompts")

    if scam_words and not triggers:
        triggers.append("fraud-related phrases")
    return triggers


def generate_social_friendly_summary(
    risk_level: str,
    scam_words: List[str],
    disaster_words: List[str],
) -> str:
    """
    Generate a human-friendly summary explaining WHY scam risk is high or low,
    mentioning specific triggers like payment requests or unverified sources.
    """
    triggers = _categorize_scam_triggers(scam_words)

    if risk_level == "high":
        if triggers:
            trigger_text = ", ".join(triggers)
            return (
                f"Scam risk is HIGH. Our AI detected multiple red flags: {trigger_text}. "
                "This content appears to pressure you into sharing money or personal details. "
                "The writing style also matches patterns often found in unverified or fraudulent sources. "
                "Do not share payment info, account numbers, or click suspicious links."
            )
        return (
            "Scam risk is HIGH. Multiple fraud-related phrases were detected. "
            "This content may come from an unverified source. "
            "Avoid sharing payment details or clicking links."
        )

    if risk_level == "medium":
        if triggers:
            trigger_text = ", ".join(triggers)
            return (
                f"Scam risk is MEDIUM. The AI found some concerning triggers: {trigger_text}. "
                "While not all such phrases indicate fraud, exercise caution. "
                "Verify the source through official channels before sharing any personal or payment information."
            )
        return (
            "Scam risk is MEDIUM. Some phrases suggest payment or link requests. "
            "Cross-check with official sources before taking any action."
        )

    # risk_level == "low"
    if disaster_words:
        return (
            "Scam risk is LOW. No payment requests, account number requests, or suspicious link prompts were detected. "
            "The content includes emergency or disaster-related words, which may indicate a legitimate alert. "
            "Our AI found the writing style consistent with credible sources."
        )
    return (
        "Scam risk is LOW. No payment requests, account number requests, or suspicious link prompts were detected. "
        "The content does not match patterns typical of unverified or fraudulent sources. "
        "Our AI found the writing style consistent with credible content."
    )


def analyze_social_text(text: str) -> Dict:
    """
    Run scam & disaster keyword checks + ML content style analysis + LIME word importance.

    Returns a JSON-serializable dict consumed directly by the API layer.
    """
    if not text or not isinstance(text, str) or not text.strip():
        return {
            "error": "No text provided for analysis.",
        }

    # Core ML prediction (uses Malayalam model automatically based on language)
    model_result = predict_content(text)
    language = model_result.get("language", "unknown")
    prob_fake = model_result.get("prob_fake", 0.0)

    # Keyword-based scam / disaster detection
    scam_words, disaster_words = detect_scam_and_disaster(text)
    risk_level = _classify_risk_level(scam_words, disaster_words)
    scam_alert = risk_level == "high"

    # LIME-based style explanation
    lime_analysis = generate_lime_word_importance(
        text, preferred_language="auto", num_features=5
    )

    # Human-friendly summary explaining WHY scam risk is high or low
    friendly_summary = generate_social_friendly_summary(
        risk_level, scam_words, disaster_words
    )

    return {
        "analysis_type": "social",
        "language": language,
        "model_prediction": model_result.get("prediction"),
        "model_confidence": model_result.get("confidence"),
        "prob_fake": prob_fake,
        "scam_words": scam_words,
        "disaster_words": disaster_words,
        "risk_level": risk_level,
        "scam_alert": scam_alert,
        "lime_word_analysis": lime_analysis,
        "friendly_summary": friendly_summary,
    }

