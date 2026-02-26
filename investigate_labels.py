#!/usr/bin/env python3
"""
SourceTrust Label Inversion Investigation

Check if model classes are inverted causing prediction errors
"""

import joblib
import numpy as np
import pandas as pd
from pathlib import Path
import sys

# Add ml_service to path
sys.path.append(str(Path(__file__).parent / "ml_service"))

from ml_service.feature_extraction import get_english_vectorizer, get_malayalam_vectorizer
from ml_service.preprocessing import clean_text, detect_language

def investigate_label_inversion():
    print("🔍 SOURCETRUST LABEL INVERSION INVESTIGATION")
    print("=" * 70)
    
    models_dir = Path("models")
    
    # Load English model and check classes
    print("\n🇺🇸 ENGLISH MODEL INVESTIGATION")
    print("-" * 40)
    
    try:
        en_model = joblib.load(models_dir / "model_en.pkl")
        print(f"✅ English model type: {type(en_model)}")
        print(f"✅ Model classes: {en_model.classes_}")
        print(f"✅ Classes shape: {en_model.classes_.shape}")
        print(f"✅ Classes dtype: {en_model.classes_.dtype}")
        
        # Check class order
        if len(en_model.classes_) == 2:
            class_0 = en_model.classes_[0]
            class_1 = en_model.classes_[1]
            print(f"   Class [0] = '{class_0}'")
            print(f"   Class [1] = '{class_1}'")
            
            if class_0 == 'fake' and class_1 == 'real':
                print("   ✅ Class order: [0]=fake, [1]=real (STANDARD)")
            elif class_0 == 'real' and class_1 == 'fake':
                print("   ⚠️  Class order: [0]=real, [1]=fake (INVERTED)")
            else:
                print(f"   ❌ Unexpected class names: {en_model.classes_}")
        
    except Exception as e:
        print(f"❌ English model loading error: {e}")
    
    # Load Malayalam model and check classes
    print("\n🇮🇳 MALAYALAM MODEL INVESTIGATION")
    print("-" * 40)
    
    try:
        mal_model = joblib.load(models_dir / "model_mal.pkl")
        print(f"✅ Malayalam model type: {type(mal_model)}")
        print(f"✅ Model classes: {mal_model.classes_}")
        print(f"✅ Classes shape: {mal_model.classes_.shape}")
        print(f"✅ Classes dtype: {mal_model.classes_.dtype}")
        
        # Check class order
        if len(mal_model.classes_) == 2:
            class_0 = mal_model.classes_[0]
            class_1 = mal_model.classes_[1]
            print(f"   Class [0] = '{class_0}'")
            print(f"   Class [1] = '{class_1}'")
            
            if class_0 == 'fake' and class_1 == 'real':
                print("   ✅ Class order: [0]=fake, [1]=real (STANDARD)")
            elif class_0 == 'real' and class_1 == 'fake':
                print("   ⚠️  Class order: [0]=real, [1]=fake (INVERTED)")
            else:
                print(f"   ❌ Unexpected class names: {mal_model.classes_}")
        
    except Exception as e:
        print(f"❌ Malayalam model loading error: {e}")
    
    # Check training data label encoding
    print("\n🏷️ TRAINING DATA LABEL ENCODING")
    print("-" * 40)
    
    data_dir = Path("data/raw")
    
    try:
        # Check fake data
        fake_en = pd.read_csv(data_dir / "fake_final.csv")
        print(f"✅ Fake English dataset shape: {fake_en.shape}")
        if 'label' in fake_en.columns:
            unique_labels = fake_en['label'].unique()
            print(f"   Unique labels in fake data: {unique_labels}")
        else:
            print("   No 'label' column found - checking other columns")
            print(f"   Columns: {list(fake_en.columns)}")
        
        # Check real data
        real_en = pd.read_csv(data_dir / "real_english_news.csv")
        print(f"✅ Real English dataset shape: {real_en.shape}")
        if 'label' in real_en.columns:
            unique_labels = real_en['label'].unique()
            print(f"   Unique labels in real data: {unique_labels}")
        else:
            print("   No 'label' column found - checking other columns")
            print(f"   Columns: {list(real_en.columns)}")
            
    except Exception as e:
        print(f"❌ Training data inspection error: {e}")
    
    # Test probability extraction logic
    print("\n🔮 PROBABILITY EXTRACTION TEST")
    print("-" * 40)
    
    test_texts = [
        "This is a real news article about government policies.",
        "SHOCKING!!! FAKE NEWS!!! CONSPIRACY!!!"
    ]
    
    try:
        from ml_service.predict_content import LanguageSpecificPredictor
        predictor = LanguageSpecificPredictor()
        
        for i, text in enumerate(test_texts):
            print(f"\n📝 Test {i+1}: '{text}'")
            
            # Clean and detect language
            cleaned_text = clean_text(text)
            language = detect_language(cleaned_text)
            print(f"   Language: {language}")
            
            # Get prediction
            result = predictor.predict_single(text)
            
            if result:
                print(f"   Prediction: {result.get('prediction', 'N/A')}")
                print(f"   Prob_fake: {result.get('prob_fake', 'N/A')}")
                print(f"   Prob_real: {result.get('prob_real', 'N/A')}")
                print(f"   Confidence: {result.get('confidence', 'N/A')}")
            else:
                print("   ❌ Prediction failed")
                
    except Exception as e:
        print(f"❌ Prediction test error: {e}")
    
    # Manual probability extraction test
    print("\n🔧 MANUAL PROBABILITY EXTRACTION")
    print("-" * 40)
    
    try:
        # Load models and vectorizers
        en_model = joblib.load(models_dir / "model_en.pkl")
        en_vectorizer = joblib.load(models_dir / "vectorizer_en.pkl")
        
        # Test text
        test_text = "This is a test news article."
        cleaned = clean_text(test_text)
        
        # Vectorize
        X = en_vectorizer.transform([cleaned])
        
        # Get probabilities
        probabilities = en_model.predict_proba(X)[0]
        prediction = en_model.predict(X)[0]
        
        print(f"Test text: '{test_text}'")
        print(f"Model classes: {en_model.classes_}")
        print(f"Probabilities: {probabilities}")
        print(f"Prediction: '{prediction}'")
        
        # Map probabilities to labels
        prob_fake = probabilities[0] if en_model.classes_[0] == 'fake' else probabilities[1]
        prob_real = probabilities[1] if en_model.classes_[1] == 'real' else probabilities[0]
        
        print(f"Prob_fake (current logic): {prob_fake}")
        print(f"Prob_real (current logic): {prob_real}")
        
        # Check if this makes sense
        if prediction == 'fake' and prob_fake > prob_real:
            print("✅ Probability mapping consistent")
        elif prediction == 'real' and prob_real > prob_fake:
            print("✅ Probability mapping consistent")
        else:
            print("⚠️  Probability mapping INCONSISTENT - possible inversion")
            
    except Exception as e:
        print(f"❌ Manual test error: {e}")
    
    print("\n🎯 LABEL INVERSION CONCLUSION")
    print("-" * 40)
    print("Check the above results to determine:")
    print("1. Model class order ([0]=fake vs [0]=real)")
    print("2. Probability extraction logic")
    print("3. Whether inversion exists")
    print("4. If inference logic needs fixing")

if __name__ == "__main__":
    investigate_label_inversion()
