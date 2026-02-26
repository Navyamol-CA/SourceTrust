import joblib
import os
import numpy as np
from pathlib import Path
import time

# Always use package-relative imports when accessed as ml_service.predict_content
from .preprocessing import clean_text, detect_language, calculate_credibility_indicators
from .feature_extraction import load_vectorizer
from .safety_logger import (
    log_analysis_start, log_preprocessing_stats, log_language_distribution,
    log_model_usage, log_credibility_indicators, log_score_calculation,
    log_bias_adjustment, log_analysis_complete, log_error
)

class LanguageSpecificPredictor:
    """Handles language-specific model loading and prediction"""
    
    def __init__(self):
        self.models = {}
        self.vectorizers = {}
        self.base_dir = Path(__file__).resolve().parent.parent / "models"
        self._load_models()
    
    def _load_models(self):
        """Load language-specific models and vectorizers"""
        try:
            # Try to load language-specific models
            en_model_path = self.base_dir / "model_en.pkl"
            mal_model_path = self.base_dir / "model_mal.pkl"
            
            if en_model_path.exists():
                self.models['en'] = joblib.load(en_model_path)
                self.vectorizers['en'] = load_vectorizer('en')
                print("English model loaded successfully")
            
            if mal_model_path.exists():
                self.models['ml'] = joblib.load(mal_model_path)
                self.vectorizers['ml'] = load_vectorizer('ml')
                print("Malayalam model loaded successfully")
            
            # Fallback to generic model if language-specific models don't exist
            if not self.models:
                self._load_generic_model()
                
        except Exception as e:
            print(f"Warning: Failed to load language-specific models: {e}")
            self._load_generic_model()
    
    def _load_generic_model(self):
        """Load generic model as fallback"""
        base_dir = Path(__file__).resolve().parent
        
        model_paths = [
            base_dir.parent / "model.pkl",
            base_dir / "model.pkl",
            "model.pkl"
        ]
        
        vectorizer_paths = [
            base_dir.parent / "vectorizer.pkl",
            base_dir / "vectorizer.pkl",
            "vectorizer.pkl"
        ]
        
        for path in model_paths:
            if path.exists():
                self.models['generic'] = joblib.load(path)
                break
        
        for path in vectorizer_paths:
            if path.exists():
                self.vectorizers['generic'] = joblib.load(path)
                break
        
        if self.models.get('generic') and self.vectorizers.get('generic'):
            print("Generic model loaded as fallback")
    
    def predict_single(self, text):
        """Predict credibility of a single text with language detection"""
        if not text or not isinstance(text, str):
            return self._get_default_result()
        
        try:
            # Detect language
            language = detect_language(text)
            
            # Clean text
            cleaned_text = clean_text(text, remove_stopwords=False)
            
            if not cleaned_text:
                return self._get_default_result()
            
            # Get appropriate model and vectorizer
            if language in self.models and language in self.vectorizers:
                model = self.models[language]
                vectorizer = self.vectorizers[language]
            else:
                # Fallback to generic model
                model = self.models.get('generic')
                vectorizer = self.vectorizers.get('generic')
                language = 'generic'
            
            if model is None or vectorizer is None:
                return self._get_default_result("Model not available")
            
            # Vectorize text
            X = vectorizer.transform([cleaned_text])
            
            # Get probabilities
            if hasattr(model, 'predict_proba'):
                probabilities = model.predict_proba(X)[0]
                # CONFIRMED: Class 0 = FAKE, Class 1 = REAL
                prob_fake = probabilities[0]  # Probability of class 0 (FAKE)
                prob_real = probabilities[1]   # Probability of class 1 (REAL)
                
                # CLEAN THRESHOLD-BASED CLASSIFICATION (Internal Use Only)
                # Use 0.5 threshold for evaluation, not presentation
                prediction = 1 if prob_fake >= 0.5 else 0  # 1=fake, 0=real
                
            else:
                # Fallback for models without probability
                prediction = model.predict(X)[0]
                # CONFIRMED: Class 0 = FAKE, Class 1 = REAL
                prob_fake = 0.8 if prediction == 0 else 0.2  # 0=fake, 1=real
                prob_real = 0.2 if prediction == 0 else 0.8  # 0=fake, 1=real
            
            # Get credibility indicators
            credibility_indicators = calculate_credibility_indicators(text)
            
            # NO ADJUSTMENT - Use clean threshold-based classification
            # Remove all adjustment logic for clean interpretation
            adjusted_prob_fake = prob_fake
            adjusted_prob_real = prob_real
            
            return {
                "prediction": prediction,  # Internal use only
                "prob_fake": float(adjusted_prob_fake),
                "prob_real": float(adjusted_prob_real),
                "confidence": float(max(adjusted_prob_fake, adjusted_prob_real)),
                "language": language,
                "credibility_indicators": credibility_indicators,
                # STEP 4: Transparent logging fields
                "raw_fake_probability": float(prob_fake),
                "predicted_label": int(prediction),
                "raw_credibility": float((1 - prob_fake) * 100),
                "final_credibility_score": float(((1 - adjusted_prob_fake) * 100)),
                # Explanation field
                "explanation": "Score is derived from probabilistic language pattern analysis."
            }
            
        except Exception as e:
            return self._get_default_result(f"Prediction failed: {str(e)}")
    
    def _get_default_result(self, error_msg=None):
        """Return default result for errors"""
        result = {
            "prediction": 1,
            "prob_fake": 0.5,
            "prob_real": 0.5,
            "confidence": 0.5,
            "language": "unknown",
            "credibility_indicators": {
                "sensational_score": 0,
                "punctuation_score": 0,
                "caps_score": 0
            }
        }
        if error_msg:
            result["error"] = error_msg
        return result

# Global predictor instance
predictor = LanguageSpecificPredictor()

def predict_content(text):
    """
    Predict credibility of a single text content
    Returns: {
        "prediction": 0 or 1 (0=fake, 1=real),
        "confidence": float,
        "prob_fake": float,
        "prob_real": float,
        "language": str,
        "credibility_indicators": dict
    }
    """
    return predictor.predict_single(text)

def predict_multiple_texts(texts):
    """
    Predict credibility for multiple texts and average the results
    
    Args:
        texts: List of text strings
    
    Returns:
        dict with averaged predictions and detailed breakdown
    """
    start_time = time.time()
    
    if not texts or not isinstance(texts, list):
        log_error("INVALID_INPUT", "No valid texts provided")
        return {
            "avg_credibility_score": 0.5,
            "avg_fake_probability": 0.5,
            "total_texts": 0,
            "language_distribution": {},
            "error": "No valid texts provided"
        }
    
    results = []
    language_counts = {}
    model_usage = {}
    total_chars = 0
    
    for text in texts:
        if text and isinstance(text, str) and len(text.strip()) > 10:
            result = predict_content(text)
            results.append(result)
            total_chars += len(text)
            
            # Count language distribution
            lang = result.get('language', 'unknown')
            language_counts[lang] = language_counts.get(lang, 0) + 1
            
            # Track model usage
            model_usage[lang] = model_usage.get(lang, 0) + 1
    
    if not results:
        log_error("NO_VALID_TEXTS", "No valid texts after filtering")
        return {
            "avg_credibility_score": 0.5,
            "avg_fake_probability": 0.5,
            "total_texts": 0,
            "language_distribution": {},
            "error": "No valid texts after filtering"
        }
    
    # Log preprocessing statistics
    avg_text_length = total_chars / len(results) if results else 0
    log_preprocessing_stats(len(results), total_chars, avg_text_length)
    log_language_distribution(language_counts)
    log_model_usage(model_usage)
    
    # Calculate averages
    fake_probs = [r['prob_fake'] for r in results]
    avg_fake_prob = np.mean(fake_probs)
    std_dev = np.std(fake_probs) if len(fake_probs) > 1 else 0
    avg_credibility_score = 1.0 - avg_fake_prob  # Convert to credibility score
    
    # Calculate weighted credibility indicators
    avg_indicators = {
        'sensational_score': np.mean([r['credibility_indicators']['sensational_score'] for r in results]),
        'punctuation_score': np.mean([r['credibility_indicators']['punctuation_score'] for r in results]),
        'caps_score': np.mean([r['credibility_indicators']['caps_score'] for r in results])
    }
    
    # Log credibility indicators
    log_credibility_indicators(avg_indicators)
    
    processing_time = time.time() - start_time
    log_analysis_complete(avg_credibility_score, "Medium", processing_time)
    
    return {
        "avg_credibility_score": float(avg_credibility_score),
        "avg_fake_probability": float(avg_fake_prob),
        "std_deviation": float(std_dev),
        "total_texts": len(results),
        "language_distribution": language_counts,
        "avg_credibility_indicators": avg_indicators,
        "detailed_results": results
    }
