#!/usr/bin/env python3
"""
SourceTrust Source-Level Analysis Module
Complete source credibility assessment with aggregation
"""

import requests
import re
import time
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import numpy as np
from pathlib import Path
import sys

# Add ml_service to path
sys.path.append(str(Path(__file__).parent / "ml_service"))

from ml_service.predict_content import LanguageSpecificPredictor
from ml_service.preprocessing import clean_text

class SourceAnalyzer:
    def __init__(self):
        self.predictor = LanguageSpecificPredictor()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
    def extract_internal_links(self, url, max_links=20):
        """Extract internal content/article links from source URL"""
        try:
            print(f"🔍 Extracting links from: {url}")
            
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all links
            all_links = []
            for link in soup.find_all('a', href=True):
                href = link['href']
                
                # Convert relative URLs to absolute
                if href.startswith('/'):
                    base_url = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
                    href = urljoin(base_url, href)
                
                # Only include internal links (same domain)
                if urlparse(href).netloc == urlparse(url).netloc:
                    all_links.append(href)
            
            # Remove duplicates and limit
            unique_links = list(set(all_links))[:max_links]
            print(f"📊 Found {len(unique_links)} internal links")
            
            return unique_links
            
        except Exception as e:
            print(f"❌ Error extracting links: {e}")
            return []
    
    def fetch_content(self, url):
        """Fetch and clean content from URL"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract text content
            text = soup.get_text()
            
            # Clean text
            text = clean_text(text)
            
            # Check minimum word count
            word_count = len(text.split())
            
            if word_count < 200:
                print(f"⚠️  Skipping {url} - only {word_count} words")
                return None
            
            print(f"✅ Fetched {word_count} words from {url}")
            return text
            
        except Exception as e:
            print(f"❌ Error fetching {url}: {e}")
            return None
    
    def analyze_content(self, text):
        """Analyze single content piece using ML model"""
        try:
            result = self.predictor.predict_single(text)
            
            if result and 'prob_fake' in result:
                prob_fake = result['prob_fake']
                credibility_score = (1 - prob_fake) * 100
                
                return {
                    'prob_fake': prob_fake,
                    'credibility_score': credibility_score,
                    'language': result.get('language', 'unknown'),
                    'confidence': result.get('confidence', 0.5)
                }
            else:
                return None
                
        except Exception as e:
            print(f"❌ Error analyzing content: {e}")
            return None
    
    def compute_source_score(self, content_results):
        """Compute aggregated source-level score"""
        if not content_results:
            return None
        
        # Extract credibility scores
        credibility_scores = [r['credibility_score'] for r in content_results]
        
        # Calculate statistics
        average_credibility = np.mean(credibility_scores)
        median_credibility = np.median(credibility_scores)
        
        # Calculate percentages
        low_credibility_count = sum(1 for score in credibility_scores if score < 40)
        high_credibility_count = sum(1 for score in credibility_scores if score > 75)
        
        percentage_low = (low_credibility_count / len(credibility_scores)) * 100
        percentage_high = (high_credibility_count / len(credibility_scores)) * 100
        
        # Final source score
        final_source_score = average_credibility
        
        # Apply stability penalty if too many low credibility contents
        if percentage_low > 40:
            penalty = final_source_score * 0.1  # 10% penalty
            final_source_score -= penalty
            print(f"⚠️  Applied {penalty:.1f} point stability penalty")
        
        # Clamp between 0-100
        final_source_score = max(0, min(100, final_source_score))
        
        return {
            'average_credibility': average_credibility,
            'median_credibility': median_credibility,
            'percentage_low': percentage_low,
            'percentage_high': percentage_high,
            'final_source_score': final_source_score,
            'content_count': len(content_results)
        }
    
    def generate_explanation(self, source_results):
        """Generate explainable AI analysis"""
        if not source_results:
            return "Unable to analyze source - insufficient content."
        
        avg_cred = source_results['average_credibility']
        
        if avg_cred > 75:
            explanation = ("Majority of analyzed contents show consistent informative linguistic patterns. "
                        "Source demonstrates high credibility with stable, factual reporting style.")
        elif avg_cred >= 40:
            explanation = ("Source shows mixed credibility signals. Some contents demonstrate "
                        "informative patterns while others show varying levels of sensational "
                        "or unreliable characteristics.")
        else:
            explanation = ("Multiple contents contain linguistic signals associated with "
                        "sensational or unreliable patterns. Source demonstrates "
                        "inconsistent credibility with potential misinformation indicators.")
        
        # Add methodology note
        explanation += (" Score derived from aggregated probabilistic language pattern analysis "
                      f"across {source_results['content_count']} contents.")
        
        return explanation
    
    def analyze_source(self, url):
        """Main source analysis pipeline"""
        print(f"🎯 Starting SourceTrust analysis for: {url}")
        print("=" * 60)
        
        try:
            # STEP 1: Extract internal links
            internal_links = self.extract_internal_links(url, max_links=20)
            
            if not internal_links:
                return self._error_response("No internal links found", url)
            
            # STEP 2: Fetch and analyze content
            content_results = []
            
            print(f"\n📝 Analyzing up to {len(internal_links)} content pages...")
            
            for i, link in enumerate(internal_links):
                print(f"\n--- Content {i+1}/{len(internal_links)} ---")
                
                content = self.fetch_content(link)
                if content:
                    analysis = self.analyze_content(content)
                    if analysis:
                        analysis['url'] = link
                        content_results.append(analysis)
                
                # Add delay to be respectful
                time.sleep(0.5)
            
            # Check if we have enough content
            if len(content_results) < 5:
                print(f"⚠️  Warning: Only {len(content_results)} valid pages found (minimum 5 recommended)")
            
            # STEP 3: Compute source-level score
            print(f"\n📊 Computing source-level aggregation...")
            source_results = self.compute_source_score(content_results)
            
            if not source_results:
                return self._error_response("Failed to compute source score", url)
            
            # STEP 4: Generate explanation
            print(f"\n📖 Generating explainable AI analysis...")
            explanation = self.generate_explanation(source_results)
            
            # STEP 5: Determine confidence level
            if source_results['final_source_score'] > 75:
                confidence_level = "High"
            elif source_results['final_source_score'] >= 40:
                confidence_level = "Moderate"
            else:
                confidence_level = "Low"
            
            # STEP 6: Return structured response
            return {
                "source_url": url,
                "contents_analyzed": source_results['content_count'],
                "average_credibility": round(source_results['average_credibility'], 1),
                "median_credibility": round(source_results['median_credibility'], 1),
                "low_credibility_ratio": round(source_results['percentage_low'], 1),
                "high_credibility_ratio": round(source_results['percentage_high'], 1),
                "final_source_score": round(source_results['final_source_score'], 1),
                "confidence_level": confidence_level,
                "explanation": explanation,
                "status": "success"
            }
            
        except Exception as e:
            print(f"❌ Critical error in source analysis: {e}")
            return self._error_response(f"Analysis failed: {str(e)}", url)
    
    def _error_response(self, message, url):
        """Generate structured error response"""
        return {
            "source_url": url,
            "contents_analyzed": 0,
            "average_credibility": 0,
            "median_credibility": 0,
            "low_credibility_ratio": 0,
            "high_credibility_ratio": 0,
            "final_source_score": 0,
            "confidence_level": "Low",
            "explanation": f"Analysis failed: {message}",
            "status": "error",
            "error": message
        }

def main():
    """Test the source analyzer"""
    analyzer = SourceAnalyzer()
    
    # Test URLs
    test_urls = [
        "https://www.thehindu.com/",  # Mainstream
        "https://www.bbc.com/",       # Mainstream
    ]
    
    for url in test_urls:
        result = analyzer.analyze_source(url)
        print("\n🎯 ANALYSIS RESULT:")
        print("=" * 60)
        for key, value in result.items():
            print(f"{key}: {value}")
        print("\n" + "="*60 + "\n")

if __name__ == "__main__":
    main()
