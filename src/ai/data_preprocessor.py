"""
Data Preprocessing System for AI Model Training
Handles cleaning, validation, and preparation of training data
"""

import re
import json
import asyncio
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
import logging
from loguru import logger
import hashlib
import unicodedata
from bs4 import BeautifulSoup
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import spacy
from transformers import AutoTokenizer
import torch
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
import pickle
import gzip
from concurrent.futures import ThreadPoolExecutor
import time
from datetime import datetime

@dataclass
class PreprocessingConfig:
    """Configuration for data preprocessing"""
    min_text_length: int = 50
    max_text_length: int = 5000
    remove_urls: bool = True
    remove_emails: bool = True
    remove_phone_numbers: bool = True
    remove_special_chars: bool = True
    normalize_unicode: bool = True
    remove_duplicates: bool = True
    language_detection: bool = True
    target_language: str = 'en'
    quality_threshold: float = 0.7
    profanity_filter: bool = True
    toxicity_detection: bool = True
    bias_detection: bool = True
    content_classification: bool = True

class DataPreprocessor:
    """Comprehensive data preprocessing system"""
    
    def __init__(self, config: PreprocessingConfig = None):
        self.config = config or PreprocessingConfig()
        
        # Initialize NLP tools
        self._setup_nlp_tools()
        
        # Initialize tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained("gpt2")
        
        # Load stopwords and lemmatizer
        try:
            nltk.download('stopwords', quiet=True)
            nltk.download('punkt', quiet=True)
            nltk.download('wordnet', quiet=True)
            self.stopwords = set(stopwords.words('english'))
            self.lemmatizer = WordNetLemmatizer()
        except Exception as e:
            logger.warning(f"Could not load NLTK resources: {e}")
            self.stopwords = set()
            self.lemmatizer = None
        
        # Load spaCy model for advanced NLP
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model not found. Installing...")
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
            self.nlp = spacy.load("en_core_web_sm")
        
        # Initialize quality metrics
        self.quality_metrics = {}
    
    def _setup_nlp_tools(self):
        """Setup NLP tools and models"""
        logger.info("Setting up NLP tools...")
        
        # Download required NLTK data
        try:
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)
            nltk.download('wordnet', quiet=True)
            nltk.download('averaged_perceptron_tagger', quiet=True)
        except Exception as e:
            logger.warning(f"Could not download NLTK data: {e}")
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text or not isinstance(text, str):
            return ""
        
        # Normalize unicode
        if self.config.normalize_unicode:
            text = unicodedata.normalize('NFKC', text)
        
        # Remove URLs
        if self.config.remove_urls:
            text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        
        # Remove emails
        if self.config.remove_emails:
            text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '', text)
        
        # Remove phone numbers
        if self.config.remove_phone_numbers:
            text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '', text)
        
        # Remove special characters
        if self.config.remove_special_chars:
            text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)]', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def detect_language(self, text: str) -> str:
        """Detect language of text"""
        if not self.config.language_detection:
            return self.config.target_language
        
        try:
            # Simple language detection based on common words
            english_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
            words = set(word_tokenize(text.lower()))
            english_score = len(words.intersection(english_words)) / len(words) if words else 0
            
            return 'en' if english_score > 0.3 else 'unknown'
        except Exception as e:
            logger.error(f"Language detection error: {e}")
            return 'unknown'
    
    def calculate_quality_score(self, text: str) -> float:
        """Calculate quality score for text"""
        if not text:
            return 0.0
        
        score = 1.0
        
        # Length penalty
        if len(text) < self.config.min_text_length:
            score *= 0.5
        elif len(text) > self.config.max_text_length:
            score *= 0.8
        
        # Readability score
        try:
            sentences = sent_tokenize(text)
            words = word_tokenize(text)
            
            if sentences and words:
                avg_sentence_length = len(words) / len(sentences)
                if avg_sentence_length > 50:  # Very long sentences
                    score *= 0.7
                elif avg_sentence_length < 5:  # Very short sentences
                    score *= 0.8
        except Exception as e:
            logger.error(f"Error calculating readability: {e}")
        
        # Vocabulary diversity
        try:
            unique_words = set(word.lower() for word in word_tokenize(text))
            total_words = len(word_tokenize(text))
            if total_words > 0:
                diversity = len(unique_words) / total_words
                if diversity < 0.3:  # Low vocabulary diversity
                    score *= 0.6
        except Exception as e:
            logger.error(f"Error calculating vocabulary diversity: {e}")
        
        # Check for repetitive patterns
        if self._has_repetitive_patterns(text):
            score *= 0.5
        
        return max(0.0, min(1.0, score))
    
    def _has_repetitive_patterns(self, text: str) -> bool:
        """Check for repetitive patterns in text"""
        # Check for repeated phrases
        words = text.split()
        if len(words) < 10:
            return False
        
        # Check for repeated 3-word sequences
        for i in range(len(words) - 2):
            pattern = ' '.join(words[i:i+3])
            if text.count(pattern) > 2:
                return True
        
        return False
    
    def detect_profanity(self, text: str) -> bool:
        """Detect profanity in text"""
        if not self.config.profanity_filter:
            return False
        
        # Simple profanity detection (in production, use a proper library)
        profanity_patterns = [
            r'\b(fuck|shit|bitch|ass|damn|hell)\b',
            r'\b(f\*ck|s\*it|b\*tch|a\*s)\b'
        ]
        
        text_lower = text.lower()
        for pattern in profanity_patterns:
            if re.search(pattern, text_lower):
                return True
        
        return False
    
    def detect_toxicity(self, text: str) -> float:
        """Detect toxicity level in text"""
        if not self.config.toxicity_detection:
            return 0.0
        
        # Simple toxicity detection (in production, use a proper model)
        toxic_indicators = [
            r'\b(kill|die|hate|stupid|idiot|moron)\b',
            r'\b(racist|sexist|homophobic)\b',
            r'\b(violence|attack|destroy)\b'
        ]
        
        text_lower = text.lower()
        toxicity_score = 0.0
        
        for pattern in toxic_indicators:
            matches = len(re.findall(pattern, text_lower))
            toxicity_score += matches * 0.1
        
        return min(1.0, toxicity_score)
    
    def detect_bias(self, text: str) -> Dict[str, float]:
        """Detect various types of bias in text"""
        if not self.config.bias_detection:
            return {}
        
        bias_scores = {}
        
        # Gender bias
        male_words = ['he', 'him', 'his', 'man', 'men', 'male', 'guy', 'guys']
        female_words = ['she', 'her', 'hers', 'woman', 'women', 'female', 'girl', 'girls']
        
        text_lower = text.lower()
        male_count = sum(text_lower.count(word) for word in male_words)
        female_count = sum(text_lower.count(word) for word in female_words)
        
        total_gender_words = male_count + female_count
        if total_gender_words > 0:
            bias_scores['gender_bias'] = abs(male_count - female_count) / total_gender_words
        else:
            bias_scores['gender_bias'] = 0.0
        
        # Racial bias (simplified)
        racial_indicators = [
            r'\b(black|white|asian|hispanic|latino|african|caucasian)\b',
            r'\b(race|racial|ethnicity|ethnic)\b'
        ]
        
        racial_mentions = 0
        for pattern in racial_indicators:
            racial_mentions += len(re.findall(pattern, text_lower))
        
        bias_scores['racial_bias'] = min(1.0, racial_mentions * 0.1)
        
        return bias_scores
    
    def classify_content(self, text: str) -> Dict[str, float]:
        """Classify content into different categories"""
        if not self.config.content_classification:
            return {}
        
        categories = {
            'technical': ['code', 'programming', 'algorithm', 'function', 'class', 'api'],
            'educational': ['learn', 'teach', 'education', 'study', 'research', 'knowledge'],
            'news': ['news', 'report', 'announcement', 'update', 'latest'],
            'conversational': ['hello', 'hi', 'thanks', 'please', 'sorry', 'excuse'],
            'creative': ['story', 'poem', 'creative', 'imagine', 'fantasy', 'fiction']
        }
        
        text_lower = text.lower()
        scores = {}
        
        for category, keywords in categories.items():
            score = sum(text_lower.count(keyword) for keyword in keywords)
            scores[category] = min(1.0, score * 0.1)
        
        return scores
    
    def preprocess_text(self, text: str) -> Dict[str, Any]:
        """Complete text preprocessing pipeline"""
        if not text:
            return {
                'original_text': '',
                'cleaned_text': '',
                'quality_score': 0.0,
                'language': 'unknown',
                'has_profanity': False,
                'toxicity_score': 0.0,
                'bias_scores': {},
                'content_classification': {},
                'is_valid': False
            }
        
        # Clean text
        cleaned_text = self.clean_text(text)
        
        # Detect language
        language = self.detect_language(cleaned_text)
        
        # Calculate quality score
        quality_score = self.calculate_quality_score(cleaned_text)
        
        # Detect profanity
        has_profanity = self.detect_profanity(cleaned_text)
        
        # Detect toxicity
        toxicity_score = self.detect_toxicity(cleaned_text)
        
        # Detect bias
        bias_scores = self.detect_bias(cleaned_text)
        
        # Classify content
        content_classification = self.classify_content(cleaned_text)
        
        # Determine if text is valid
        is_valid = (
            quality_score >= self.config.quality_threshold and
            language == self.config.target_language and
            not has_profanity and
            toxicity_score < 0.5 and
            len(cleaned_text) >= self.config.min_text_length
        )
        
        return {
            'original_text': text,
            'cleaned_text': cleaned_text,
            'quality_score': quality_score,
            'language': language,
            'has_profanity': has_profanity,
            'toxicity_score': toxicity_score,
            'bias_scores': bias_scores,
            'content_classification': content_classification,
            'is_valid': is_valid,
            'text_length': len(cleaned_text),
            'word_count': len(cleaned_text.split()),
            'sentence_count': len(sent_tokenize(cleaned_text)) if cleaned_text else 0
        }
    
    def preprocess_dataset(self, dataset: List[Dict[str, Any]]) -> Tuple[List[Dict], Dict[str, Any]]:
        """Preprocess entire dataset"""
        logger.info(f"Preprocessing dataset with {len(dataset)} samples...")
        
        processed_data = []
        stats = {
            'total_samples': len(dataset),
            'valid_samples': 0,
            'invalid_samples': 0,
            'quality_scores': [],
            'languages': {},
            'profanity_count': 0,
            'high_toxicity_count': 0,
            'bias_distribution': {},
            'content_distribution': {},
            'processing_time': 0
        }
        
        start_time = time.time()
        
        # Process each sample
        for i, sample in enumerate(dataset):
            if i % 1000 == 0:
                logger.info(f"Processed {i}/{len(dataset)} samples...")
            
            text = sample.get('text', '')
            processed = self.preprocess_text(text)
            
            # Update sample with preprocessing results
            sample.update(processed)
            
            # Update statistics
            stats['quality_scores'].append(processed['quality_score'])
            
            if processed['is_valid']:
                processed_data.append(sample)
                stats['valid_samples'] += 1
            else:
                stats['invalid_samples'] += 1
            
            # Language distribution
            lang = processed['language']
            stats['languages'][lang] = stats['languages'].get(lang, 0) + 1
            
            # Profanity and toxicity
            if processed['has_profanity']:
                stats['profanity_count'] += 1
            
            if processed['toxicity_score'] > 0.5:
                stats['high_toxicity_count'] += 1
            
            # Bias distribution
            for bias_type, score in processed['bias_scores'].items():
                if bias_type not in stats['bias_distribution']:
                    stats['bias_distribution'][bias_type] = []
                stats['bias_distribution'][bias_type].append(score)
            
            # Content distribution
            for content_type, score in processed['content_classification'].items():
                if content_type not in stats['content_distribution']:
                    stats['content_distribution'][content_type] = []
                stats['content_distribution'][content_type].append(score)
        
        # Calculate final statistics
        stats['processing_time'] = time.time() - start_time
        stats['avg_quality_score'] = np.mean(stats['quality_scores']) if stats['quality_scores'] else 0
        stats['valid_percentage'] = (stats['valid_samples'] / stats['total_samples']) * 100
        
        # Calculate average bias scores
        for bias_type in stats['bias_distribution']:
            stats['bias_distribution'][bias_type] = np.mean(stats['bias_distribution'][bias_type])
        
        # Calculate average content scores
        for content_type in stats['content_distribution']:
            stats['content_distribution'][content_type] = np.mean(stats['content_distribution'][content_type])
        
        logger.info(f"Preprocessing complete: {stats['valid_samples']}/{stats['total_samples']} samples valid")
        logger.info(f"Average quality score: {stats['avg_quality_score']:.3f}")
        logger.info(f"Processing time: {stats['processing_time']:.2f} seconds")
        
        return processed_data, stats
    
    def create_training_splits(self, dataset: List[Dict], train_ratio: float = 0.8, 
                              val_ratio: float = 0.1, test_ratio: float = 0.1) -> Dict[str, List[Dict]]:
        """Create training, validation, and test splits"""
        logger.info("Creating dataset splits...")
        
        # Validate ratios
        total_ratio = train_ratio + val_ratio + test_ratio
        if abs(total_ratio - 1.0) > 1e-6:
            raise ValueError("Ratios must sum to 1.0")
        
        # Shuffle dataset
        np.random.shuffle(dataset)
        
        # Calculate split indices
        n_samples = len(dataset)
        train_end = int(n_samples * train_ratio)
        val_end = train_end + int(n_samples * val_ratio)
        
        # Create splits
        splits = {
            'train': dataset[:train_end],
            'val': dataset[train_end:val_end],
            'test': dataset[val_end:]
        }
        
        logger.info(f"Dataset splits created:")
        logger.info(f"  Train: {len(splits['train'])} samples")
        logger.info(f"  Validation: {len(splits['val'])} samples")
        logger.info(f"  Test: {len(splits['test'])} samples")
        
        return splits
    
    def save_preprocessed_data(self, data: List[Dict], output_path: str):
        """Save preprocessed data to file"""
        logger.info(f"Saving preprocessed data to {output_path}")
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save as JSONL
        with open(output_path, 'w', encoding='utf-8') as f:
            for sample in data:
                f.write(json.dumps(sample) + '\n')
        
        logger.info(f"Data saved successfully: {len(data)} samples")
    
    def save_preprocessing_stats(self, stats: Dict[str, Any], output_path: str):
        """Save preprocessing statistics"""
        logger.info(f"Saving preprocessing statistics to {output_path}")
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(stats, f, indent=2)
        
        logger.info("Statistics saved successfully")

# Example usage
def main():
    """Example usage of the data preprocessor"""
    # Create configuration
    config = PreprocessingConfig(
        min_text_length=50,
        max_text_length=5000,
        quality_threshold=0.7,
        profanity_filter=True,
        toxicity_detection=True,
        bias_detection=True
    )
    
    # Initialize preprocessor
    preprocessor = DataPreprocessor(config)
    
    # Example text
    sample_texts = [
        "This is a great example of clean, educational content.",
        "Fuck this shit, I hate everything!",
        "The algorithm efficiently processes data using machine learning techniques.",
        "Hello, how are you today? Thanks for your help!",
        "This is a very short text."
    ]
    
    # Process each text
    for text in sample_texts:
        result = preprocessor.preprocess_text(text)
        print(f"\nOriginal: {text}")
        print(f"Cleaned: {result['cleaned_text']}")
        print(f"Quality: {result['quality_score']:.3f}")
        print(f"Valid: {result['is_valid']}")
        print(f"Toxicity: {result['toxicity_score']:.3f}")

if __name__ == "__main__":
    main() 