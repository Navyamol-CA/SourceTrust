from sklearn.feature_extraction.text import TfidfVectorizer

def get_vectorizer():
    return TfidfVectorizer(
        analyzer="char",
        ngram_range=(3,5),
        max_features=5000
    )
