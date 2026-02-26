#!/usr/bin/env python3
"""
SourceTrust Post-Fix Validation Script
Complete statistical validation after label inversion fix
"""

import pandas as pd
import numpy as np
import joblib
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, classification_report
from sklearn.model_selection import train_test_split
from pathlib import Path
import sys

# Add ml_service to path
sys.path.append(str(Path(__file__).parent / "ml_service"))

from ml_service.feature_extraction import get_english_vectorizer, get_malayalam_vectorizer
from ml_service.preprocessing import clean_text, detect_language
from ml_service.predict_content import LanguageSpecificPredictor

class PostFixValidator:
    def __init__(self):
        self.predictor = LanguageSpecificPredictor()
        self.data_dir = Path("data/raw")
        
    def load_validation_data(self):
        """Load and prepare validation data"""
        print("🔍 STEP 1: Loading Validation Data")
        print("=" * 60)
        
        datasets = {}
        validation_texts = []
        validation_labels = []
        
        # Load datasets
        try:
            fake_en = pd.read_csv(self.data_dir / "fake_final.csv")
            real_en = pd.read_csv(self.data_dir / "real_english_news.csv")
            fake_mal = pd.read_csv(self.data_dir / "fake_mal_clean.csv")
            real_mal = pd.read_csv(self.data_dir / "real_mal_clean.csv")
            
            print(f"✅ Fake English: {len(fake_en)} samples")
            print(f"✅ Real English: {len(real_en)} samples")
            print(f"✅ Fake Malayalam: {len(fake_mal)} samples")
            print(f"✅ Real Malayalam: {len(real_mal)} samples")
            
            # Sample validation data (25% of each dataset)
            for name, df, label in [
                ('fake_en', fake_en, 1),  # 1 = fake
                ('real_en', real_en, 0),  # 0 = real
                ('fake_mal', fake_mal, 1),
                ('real_mal', real_mal, 0)
            ]:
                sample_size = min(100, len(df) // 4)  # 25% or 100 samples max
                sample_df = df.sample(n=sample_size, random_state=42)
                
                for _, row in sample_df.iterrows():
                    text = str(row.get('text', row.get('content', '')))
                    if len(text.strip()) > 10:  # Filter very short texts
                        validation_texts.append(text)
                        validation_labels.append(label)
            
            print(f"📊 Total validation samples: {len(validation_texts)}")
            print(f"   Fake samples: {sum(validation_labels)}")
            print(f"   Real samples: {len(validation_labels) - sum(validation_labels)}")
            
            return validation_texts, validation_labels
            
        except Exception as e:
            print(f"❌ Data loading error: {e}")
            return [], []
    
    def run_validation_evaluation(self, texts, labels):
        """Run complete validation evaluation"""
        print("\n🧪 STEP 1: Full Post-Fix Validation")
        print("=" * 60)
        
        predictions = []
        probabilities = []
        
        print("🔮 Running predictions...")
        for i, text in enumerate(texts):
            try:
                result = self.predictor.predict_single(text)
                if result and 'prediction' in result:
                    predictions.append(result['prediction'])
                    probabilities.append(result.get('prob_fake', 0.5))
                    
                if (i + 1) % 50 == 0:
                    print(f"   Processed {i + 1}/{len(texts)} samples")
            except Exception as e:
                print(f"❌ Prediction failed for sample {i}: {e}")
                continue
        
        if len(predictions) != len(labels):
            print(f"❌ Prediction mismatch: {len(predictions)} vs {len(labels)}")
            return None
        
        # Calculate metrics
        accuracy = accuracy_score(labels, predictions)
        precision = precision_score(labels, predictions, average='binary')
        recall = recall_score(labels, predictions, average='binary')
        f1 = f1_score(labels, predictions, average='binary')
        
        # ROC-AUC
        try:
            roc_auc = roc_auc_score(labels, probabilities)
        except:
            roc_auc = 0.5  # Default if calculation fails
        
        # Confusion matrix
        cm = confusion_matrix(labels, predictions)
        tn, fp, fn, tp = cm.ravel()
        
        print(f"\n📈 VALIDATION METRICS:")
        print(f"   Accuracy:  {accuracy:.3f}")
        print(f"   Precision: {precision:.3f}")
        print(f"   Recall:    {recall:.3f}")
        print(f"   F1-Score:  {f1:.3f}")
        print(f"   ROC-AUC:   {roc_auc:.3f}")
        
        print(f"\n🔢 CONFUSION MATRIX:")
        print(f"   True Negatives (Real correctly identified): {tn}")
        print(f"   False Positives (Real misclassified as Fake): {fp}")
        print(f"   False Negatives (Fake misclassified as Real): {fn}")
        print(f"   True Positives (Fake correctly identified): {tp}")
        
        # Probability analysis by class
        labels_arr = np.array(labels)
        probs_arr = np.array(probabilities)
        
        real_probs = probs_arr[labels_arr == 0]
        fake_probs = probs_arr[labels_arr == 1]
        
        print(f"\n📊 PROBABILITY ANALYSIS BY CLASS:")
        if len(real_probs) > 0:
            print(f"   REAL samples - Avg fake probability: {np.mean(real_probs):.3f}")
            print(f"                 Std dev: {np.std(real_probs):.3f}")
            print(f"                 Range: {np.min(real_probs):.3f} - {np.max(real_probs):.3f}")
        
        if len(fake_probs) > 0:
            print(f"   FAKE samples - Avg fake probability: {np.mean(fake_probs):.3f}")
            print(f"                 Std dev: {np.std(fake_probs):.3f}")
            print(f"                 Range: {np.min(fake_probs):.3f} - {np.max(fake_probs):.3f}")
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'roc_auc': roc_auc,
            'confusion_matrix': cm,
            'real_probs': real_probs,
            'fake_probs': fake_probs,
            'all_probs': probs_arr
        }
    
    def step2_probability_distribution(self, all_probs):
        """STEP 2: Probability Distribution Check"""
        print("\n📊 STEP 2: Probability Distribution Check")
        print("=" * 60)
        
        mean_prob = np.mean(all_probs)
        std_prob = np.std(all_probs)
        min_prob = np.min(all_probs)
        max_prob = np.max(all_probs)
        
        print(f"📈 PROBABILITY DISTRIBUTION:")
        print(f"   Mean fake probability: {mean_prob:.3f}")
        print(f"   Standard deviation: {std_prob:.3f}")
        print(f"   Min value: {min_prob:.3f}")
        print(f"   Max value: {max_prob:.3f}")
        
        # Check for skewness
        if mean_prob > 0.8:
            print("⚠️  WARNING: Probabilities skewed toward high fake values")
        elif mean_prob < 0.2:
            print("⚠️  WARNING: Probabilities skewed toward low fake values")
        else:
            print("✅ Probability distribution appears balanced")
        
        return {
            'mean': mean_prob,
            'std': std_prob,
            'min': min_prob,
            'max': max_prob
        }
    
    def step3_check_credibility_formula(self):
        """STEP 3: Check current credibility formula"""
        print("\n🔧 STEP 3: Credibility Formula Check")
        print("=" * 60)
        
        # Test current formula
        test_probs = [0.2, 0.5, 0.8]
        
        print("📊 CURRENT FORMULA TEST:")
        for prob in test_probs:
            linear_cred = (1 - prob) * 100
            power_cred = (1 - prob) ** 1.5 * 100
            
            print(f"   Fake prob {prob}: Linear={linear_cred:.1f}%, Power={power_cred:.1f}%")
        
        print("\n🔄 RECOMMENDED CHANGE:")
        print("   FROM: credibility = (1 - avg_fake_prob) ** 1.5 * 100")
        print("   TO:   credibility = (1 - avg_fake_prob) * 100")
        print("   REASON: More explainable, less artificial shaping")
    
    def step4_transparent_logging_test(self):
        """STEP 4: Test transparent logging"""
        print("\n📝 STEP 4: Transparent Logging Test")
        print("=" * 60)
        
        test_text = "This is a real news article about government policies."
        result = self.predictor.predict_single(test_text)
        
        if result:
            fake_prob = result.get('prob_fake', 0)
            prediction = result.get('prediction', 0)
            raw_credibility = (1 - fake_prob) * 100
            
            print("📊 TRANSPARENT OUTPUT EXAMPLE:")
            print(f"   Text: '{test_text}'")
            print(f"   Raw fake probability: {fake_prob:.3f}")
            print(f"   Predicted label: {prediction} (0=real, 1=fake)")
            print(f"   Raw credibility (1-prob): {raw_credibility:.1f}%")
            print(f"   Final credibility score: {result.get('credibility_score', 'N/A')}")
            print(f"   Language: {result.get('language', 'N/A')}")
            print(f"   Confidence: {result.get('confidence', 'N/A')}")
        else:
            print("❌ Failed to get prediction result")
    
    def step5_accuracy_check(self, metrics):
        """STEP 5: Accuracy check and debugging info"""
        print("\n🎯 STEP 5: Accuracy Check")
        print("=" * 60)
        
        accuracy = metrics['accuracy'] if metrics else 0
        
        print(f"📈 Current Accuracy: {accuracy:.3f}")
        
        if accuracy < 0.75:
            print("⚠️  ACCURACY < 75% - DEBUGGING INFORMATION:")
            self.print_debugging_info()
        else:
            print("✅ ACCURACY ≥ 75% - Model performance acceptable")
    
    def print_debugging_info(self):
        """Print debugging information for low accuracy"""
        print("\n🔍 DEBUGGING INFORMATION:")
        
        # Training class distribution
        print("\n📊 TRAINING CLASS DISTRIBUTION:")
        try:
            fake_en = pd.read_csv(self.data_dir / "fake_final.csv")
            real_en = pd.read_csv(self.data_dir / "real_english_news.csv")
            fake_mal = pd.read_csv(self.data_dir / "fake_mal_clean.csv")
            real_mal = pd.read_csv(self.data_dir / "real_mal_clean.csv")
            
            total_fake = len(fake_en) + len(fake_mal)
            total_real = len(real_en) + len(real_mal)
            total_samples = total_fake + total_real
            
            print(f"   Fake samples: {total_fake:,} ({total_fake/total_samples*100:.1f}%)")
            print(f"   Real samples: {total_real:,} ({total_real/total_samples*100:.1f}%)")
            print(f"   Total samples: {total_samples:,}")
            
        except Exception as e:
            print(f"   ❌ Could not load training data: {e}")
        
        # Model information
        print("\n🤖 MODEL INFORMATION:")
        try:
            en_model = joblib.load("models/model_en.pkl")
            mal_model = joblib.load("models/model_mal.pkl")
            
            print(f"   English model: {type(en_model).__name__}")
            print(f"   Malayalam model: {type(mal_model).__name__}")
            print(f"   English classes: {en_model.classes_}")
            print(f"   Malayalam classes: {mal_model.classes_}")
            
        except Exception as e:
            print(f"   ❌ Could not load models: {e}")
        
        # Vectorizer information
        print("\n🔤 VECTORIZER INFORMATION:")
        try:
            en_vectorizer = joblib.load("models/vectorizer_en.pkl")
            mal_vectorizer = joblib.load("models/vectorizer_mal.pkl")
            
            print(f"   English vocab size: {len(en_vectorizer.vocabulary_):,}")
            print(f"   Malayalam vocab size: {len(mal_vectorizer.vocabulary_):,}")
            
        except Exception as e:
            print(f"   ❌ Could not load vectorizers: {e}")
        
        # Sample preprocessed texts
        print("\n📝 PREPROCESSED TEXT SAMPLES:")
        try:
            samples = [
                ("Real news", "The government announced new economic policies today."),
                ("Real news", "Scientists published research in peer-reviewed journal."),
                ("Real news", "Local authorities approved infrastructure projects."),
                ("Fake news", "SHOCKING!!! UNBELIEVABLE DISCOVERY!!! MUST READ!!!"),
                ("Fake news", "CONSPIRACY REVEALED!!! GOVERNMENT HIDING TRUTH!!!"),
                ("Fake news", "AMAZING discovery changes EVERYTHING!!!")
            ]
            
            for label, text in samples:
                cleaned = clean_text(text)
                language = detect_language(cleaned)
                print(f"   {label}: '{cleaned[:100]}...' (Lang: {language})")
                
        except Exception as e:
            print(f"   ❌ Preprocessing error: {e}")
    
    def run_complete_validation(self):
        """Run all validation steps"""
        print("🔍 SOURCETRUST POST-FIX VALIDATION")
        print("=" * 80)
        
        # Step 1: Load data and run validation
        texts, labels = self.load_validation_data()
        if not texts:
            print("❌ No validation data available")
            return
        
        metrics = self.run_validation_evaluation(texts, labels)
        
        if metrics:
            # Step 2: Probability distribution
            self.step2_probability_distribution(metrics['all_probs'])
            
            # Step 3: Check credibility formula
            self.step3_check_credibility_formula()
            
            # Step 4: Transparent logging test
            self.step4_transparent_logging_test()
            
            # Step 5: Accuracy check
            self.step5_accuracy_check(metrics)
        
        print("\n🎯 VALIDATION COMPLETE")
        print("=" * 60)
        print("✅ All validation steps completed")
        print("📋 Review the results above for model readiness")

if __name__ == "__main__":
    validator = PostFixValidator()
    validator.run_complete_validation()
