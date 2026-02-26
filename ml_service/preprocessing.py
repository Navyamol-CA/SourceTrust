import re
import string
from langdetect import detect
from nltk.corpus import stopwords

# Download stopwords if not present
try:
    import nltk
    nltk.data.find('corpora/stopwords')
except LookupError:
    import nltk
    nltk.download('stopwords')

def clean_text(text, remove_stopwords=True, language='auto'):
    """
    Complete NLP preprocessing pipeline
    
    Args:
        text: Input text to clean
        remove_stopwords: Whether to remove stopwords (default: True)
        language: Language for stopwords ('en', 'ml', or 'auto')
    
    Returns:
        Cleaned text
    """
    if not text or not isinstance(text, str):
        return ""
    
    # 1. Lowercasing
    text = text.lower()
    
    # 2. Remove URLs
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    
    # 3. Remove HTML tags
    text = re.sub(r'<.*?>', '', text)
    
    # 4. Remove email addresses
    text = re.sub(r'\S+@\S+', '', text)
    
    # 5. Remove numbers entirely
    text = re.sub(r'\d+', '', text)
    
    # 6. Keep only letters and sentence punctuation - updated regex
    text = re.sub(r'[^a-zA-Z\u0D00-\u0D7F\s.,!?]', ' ', text)
    
    # 7. Remove extra spaces and newlines
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    
    # 8. Optional stopword removal (enabled by default)
    if remove_stopwords:
        text = _remove_stopwords(text, language)
    
    return text

def _remove_stopwords(text, language):
    """Remove stopwords based on language"""
    try:
        if language == 'auto':
            detected_lang = detect_language(text)
        else:
            detected_lang = language
        
        if detected_lang == 'en':
            stop_words = set(stopwords.words('english'))
        elif detected_lang == 'ml':
            # Malayalam stopwords (expanded list - 100+ common stopwords)
            malayalam_stopwords = {
                # Basic pronouns and common words
                'അത്', 'ഈ', 'അവൻ', 'അവൾ', 'അവർ', 'ഞാൻ', 'നീ', 'നിങ്ങൾ', 'അത്', 'ഇത്',
                'അവിടെ', 'ഇവിടെ', 'എവിടെ', 'എപ്പോൾ', 'എങ്ങനെ', 'എന്ത്', 'എന്തുകൊണ്ട്',
                'വേണം', 'ഉണ്ട്', 'ഇല്ല', 'ആണ്', 'ആയിരുന്നു', 'അല്ല', 'എന്നാൽ', 'പക്ഷേ',
                'കാരണം', 'അതിനാൽ', 'പിന്നീട്', 'ആദ്യം', 'ഒടുവിൽ', 'മാത്രം', 'വും', 'ഉം',
                
                # Question words and connectors
                'എന്താണ്', 'എങ്ങനെ', 'എവിടെ', 'എവിൽ', 'എവിടെയും', 'എന്തായാലും', 'എന്തിനു',
                'എന്തിനാൽ', 'എന്തുകൊണ്ട്', 'എങ്കിൽ', 'എങ്ങനെയാണ്', 'എന്തുപറ്റി',
                
                # Time and place indicators
                'ഇന്ന്', 'നാളെ', 'നാളെ', 'ഇന്നലെ', 'ഇന്നലെ', 'ഇവിടെ', 'അവിടെ', 'അവിടെയും',
                'ഇവിടെയും', 'അവിടെയും', 'ഒരു', 'രണ്ട്', '�ിലച്ച്', 'നാലു', 'അഞ്ച്',
                
                # Common verbs and actions
                'വരുന്നു', 'പറഞ്ഞു', 'നൽകി', 'ചെയ്തു', 'കഴിഞ്ഞു', 'പോയി', 'വന്നു', 'കിട്ടു',
                'വന്ന', 'പറയുന്നു', '�ിഞ്ഞു', 'നൽകിയിരുന്നു', 'ചെയ്തിരുന്നു',
                
                # Adjectives and descriptors
                'പുതിയ', 'പഴയ', 'വലിയ', 'ചെറിയ', 'നല്ലാത്ത', 'ശരിയായ', 'തെറ്റിയായ',
                'ഉയർന്ന', 'താഴ്ന്ന', 'ഉയരുന്ന', 'താണ്ടിയ', 'മന്ദമായ', '�ക്കമുള്ള',
                
                # Conjunctions and particles
                'പക്ഷേ', 'അതുകൊണ്ട്', 'അതുകൊണ്ടാണ്', 'അതിനാൽ', 'അതുപോലെ', 'അപ്പോൾ', 'അതേയുള്ളൂ',
                'എന്നാൽ', 'എങ്കിൽ', 'അതിനു', 'അതിനും', 'അതുവരെ', 'അവരെ', 'അവരുടെ',
                
                # Additional common words
                'ഒന്ന്', 'ഒന്നാൽ', 'ഒരുപക്ഷെ', 'ഒരുപക്ഷേ', 'മാത്രമേ', 'മാത്രമായി', '�ിലച്ചും',
                'എല്ലാതെ', 'എല്ലാതെയും', 'എല്ലാതെതന്നെ', 'എപ്പോഴും', '�ിയായി', '�ിയാക്കുക',
                'ഒരുമില്ല', 'ഒന്നുമില്ല', 'ആരും', 'ആരെയും', 'ആരെയും', 'എവരെയും', '�ിയാവുക'
            }
            stop_words = malayalam_stopwords
        else:
            return text  # No stopwords for unknown languages
        
        words = text.split()
        filtered_words = [word for word in words if word.lower() not in stop_words]
        return ' '.join(filtered_words)
        
    except Exception:
        return text  # Return original text if stopword removal fails

def detect_language(text):
    """Detect language of text (en, ml, or unknown)"""
    try:
        # Check for Malayalam characters first
        if re.search(r'[\u0D00-\u0D7F]', text):
            return 'ml'
        
        # Use langdetect for other languages
        detected = detect(text)
        return 'en' if detected == 'en' else 'unknown'
    except:
        return 'unknown'

def calculate_credibility_indicators(text):
    """
    Calculate rule-based credibility indicators
    
    Returns:
        dict with sensational_score, punctuation_score, caps_score
    """
    if not text:
        return {'sensational_score': 0, 'punctuation_score': 0, 'caps_score': 0}
    
    # Sensational keywords for English and Malayalam
    sensational_keywords_en = [
        'shocking', 'unbelievable', 'incredible', 'amazing', 'miracle',
        'scandal', 'conspiracy', 'cover-up', 'exposed', 'revealed',
        'breaking', 'urgent', 'alert', 'danger', 'crisis', 'emergency'
    ]
    
    sensational_keywords_ml = [
        'ഞെട്ടിക്കുന്ന', 'അവിശ്വസനീയം', 'അത്ഭുതം', 'അതിശയം', 'ദുരന്തം',
        'അപകടം', 'അടിയന്തരം', 'തകർച്ച', 'വെളിപ്പെടുത്തി', 'തുറന്നുപറഞ്ഞു',
        'ആക്ഷേപം', 'ഗൂഢാലോചന', 'വെളിപ്പാട്', 'അതിജീവനം'
    ]
    
    text_lower = text.lower()
    
    # Count sensational keywords
    sensational_count = 0
    for keyword in sensational_keywords_en:
        sensational_count += text_lower.count(keyword)
    for keyword in sensational_keywords_ml:
        sensational_count += text_lower.count(keyword)
    
    sensational_score = min(sensational_count / 10.0, 1.0)  # Normalize to 0-1
    
    # Excessive punctuation (more than 3 consecutive punctuation marks)
    excessive_punct = len(re.findall(r'[!?]{3,}|[.]{4,}', text))
    punctuation_score = min(excessive_punct / 5.0, 1.0)  # Normalize to 0-1
    
    # ALL CAPS words (excluding short words)
    caps_words = len(re.findall(r'\b[A-Z]{3,}\b', text))
    caps_score = min(caps_words / 10.0, 1.0)  # Normalize to 0-1
    
    return {
        'sensational_score': sensational_score,
        'punctuation_score': punctuation_score,
        'caps_score': caps_score
    }
