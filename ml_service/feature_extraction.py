from sklearn.feature_extraction.text import TfidfVectorizer
import joblib
import os
from pathlib import Path

def get_english_vectorizer():
    """Create TF-IDF vectorizer for English with word n-grams (1,2)"""
    return TfidfVectorizer(
        analyzer='word',
        ngram_range=(1, 2),
        max_features=10000,
        min_df=2,
        max_df=0.95,
        lowercase=False,  # Already handled in preprocessing
        stop_words=None,  # Handled in preprocessing
        strip_accents='unicode'
    )

def get_malayalam_vectorizer():
    """Create TF-IDF vectorizer for Malayalam with word n-grams (1,2)"""
    return TfidfVectorizer(
        analyzer='word',
        ngram_range=(1, 2),
        max_features=10000,
        min_df=2,
        max_df=0.95,
        lowercase=False,  # Already handled in preprocessing
        stop_words=None,  # Handled in preprocessing
        strip_accents='unicode',
        token_pattern=r'(?u)\b[\w\u0D00-\u0D7F]+\b'  # Include Malayalam Unicode
    )

def create_and_save_vectorizers():
    """Create and save vectorizers for both languages"""
    base_dir = Path(__file__).resolve().parent.parent / "models"
    base_dir.mkdir(exist_ok=True)
    
    # Create vectorizers
    en_vectorizer = get_english_vectorizer()
    mal_vectorizer = get_malayalam_vectorizer()
    
    # Save vectorizers
    en_path = base_dir / "vectorizer_en.pkl"
    mal_path = base_dir / "vectorizer_mal.pkl"
    
    joblib.dump(en_vectorizer, en_path)
    joblib.dump(mal_vectorizer, mal_path)
    
    print(f"English vectorizer saved to {en_path}")
    print(f"Malayalam vectorizer saved to {mal_path}")
    
    return en_vectorizer, mal_vectorizer

def load_vectorizer(language):
    """Load saved vectorizer for specific language"""
    base_dir = Path(__file__).resolve().parent.parent / "models"
    
    if language == 'en':
        path = base_dir / "vectorizer_en.pkl"
    elif language == 'ml':
        path = base_dir / "vectorizer_mal.pkl"
    else:
        raise ValueError(f"Unsupported language: {language}")
    
    if not path.exists():
        raise FileNotFoundError(f"Vectorizer not found at {path}")
    
    return joblib.load(path)

# Legacy function for backward compatibility
def get_vectorizer():
    """Legacy function - returns character-based vectorizer"""
    return TfidfVectorizer(
        analyzer="char",
        ngram_range=(3,5),
        max_features=5000
    )
