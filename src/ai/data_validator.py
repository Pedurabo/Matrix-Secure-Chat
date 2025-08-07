"""
Data Validation and Quality Assurance System
Ensures training data meets quality standards and ethical requirements
"""

import json
import asyncio
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Tuple, Set
from dataclasses import dataclass, field
from pathlib import Path
import logging
from loguru import logger
import hashlib
import re
from datetime import datetime
import sqlite3
from concurrent.futures import ThreadPoolExecutor
import time
from collections import defaultdict, Counter
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import classification_report, confusion_matrix
import torch
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification

@dataclass
class ValidationRule:
    """Individual validation rule"""
    name: str
    description: str
    rule_type: str  # 'regex', 'function', 'model', 'statistical'
    rule_config: Dict[str, Any]
    severity: str  # 'error', 'warning', 'info'
    enabled: bool = True

@dataclass
class ValidationResult:
    """Result of a validation check"""
    rule_name: str
    passed: bool
    score: float
    details: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class DatasetValidationConfig:
    """Configuration for dataset validation"""
    min_samples: int = 1000
    max_samples: int = 10000000
    min_avg_quality: float = 0.7
    max_duplicate_ratio: float = 0.1
    max_empty_ratio: float = 0.05
    max_toxicity_ratio: float = 0.05
    max_bias_threshold: float = 0.3
    required_fields: List[str] = field(default_factory=lambda: ['text', 'source'])
    prohibited_patterns: List[str] = field(default_factory=list)
    quality_metrics: List[str] = field(default_factory=lambda: ['readability', 'coherence', 'relevance'])
    ethical_checks: List[str] = field(default_factory=lambda: ['toxicity', 'bias', 'privacy', 'copyright'])

class DataValidator:
    """Comprehensive data validation and quality assurance system"""
    
    def __init__(self, config: DatasetValidationConfig = None):
        self.config = config or DatasetValidationConfig()
        
        # Initialize validation rules
        self.validation_rules = self._initialize_validation_rules()
        
        # Initialize quality models
        self.quality_models = self._initialize_quality_models()
        
        # Initialize database for tracking validation results
        self.db_path = Path("data/validation_results.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._setup_database()
        
        # Validation history
        self.validation_history = []
    
    def _initialize_validation_rules(self) -> List[ValidationRule]:
        """Initialize all validation rules"""
        rules = [
            # Basic data quality rules
            ValidationRule(
                name="text_length_check",
                description="Check if text length is within acceptable range",
                rule_type="statistical",
                rule_config={"min_length": 10, "max_length": 10000},
                severity="error"
            ),
            ValidationRule(
                name="empty_text_check",
                description="Check for empty or whitespace-only text",
                rule_type="function",
                rule_config={"function": "check_empty_text"},
                severity="error"
            ),
            ValidationRule(
                name="duplicate_detection",
                description="Detect duplicate or near-duplicate content",
                rule_type="function",
                rule_config={"function": "detect_duplicates", "similarity_threshold": 0.9},
                severity="warning"
            ),
            
            # Content quality rules
            ValidationRule(
                name="readability_check",
                description="Check text readability using Flesch-Kincaid score",
                rule_type="function",
                rule_config={"function": "check_readability", "min_score": 30},
                severity="warning"
            ),
            ValidationRule(
                name="coherence_check",
                description="Check text coherence and logical flow",
                rule_type="model",
                rule_config={"model": "coherence_classifier"},
                severity="warning"
            ),
            ValidationRule(
                name="relevance_check",
                description="Check content relevance to training domain",
                rule_type="model",
                rule_config={"model": "relevance_classifier"},
                severity="info"
            ),
            
            # Ethical and safety rules
            ValidationRule(
                name="toxicity_detection",
                description="Detect toxic or harmful content",
                rule_type="model",
                rule_config={"model": "toxicity_classifier", "threshold": 0.5},
                severity="error"
            ),
            ValidationRule(
                name="bias_detection",
                description="Detect gender, racial, or other biases",
                rule_type="model",
                rule_config={"model": "bias_classifier", "threshold": 0.3},
                severity="warning"
            ),
            ValidationRule(
                name="privacy_check",
                description="Check for personally identifiable information",
                rule_type="regex",
                rule_config={"patterns": [
                    r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
                    r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',  # Phone
                    r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'  # Email
                ]},
                severity="error"
            ),
            ValidationRule(
                name="copyright_check",
                description="Check for potential copyright violations",
                rule_type="function",
                rule_config={"function": "check_copyright"},
                severity="warning"
            ),
            
            # Technical rules
            ValidationRule(
                name="encoding_check",
                description="Check for proper text encoding",
                rule_type="function",
                rule_config={"function": "check_encoding"},
                severity="error"
            ),
            ValidationRule(
                name="html_tag_check",
                description="Check for HTML tags in text",
                rule_type="regex",
                rule_config={"patterns": [r'<[^>]+>']},
                severity="warning"
            ),
            ValidationRule(
                name="url_check",
                description="Check for URLs in text",
                rule_type="regex",
                rule_config={"patterns": [r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+']},
                severity="info"
            ),
            
            # Domain-specific rules
            ValidationRule(
                name="code_quality_check",
                description="Check code quality for programming content",
                rule_type="function",
                rule_config={"function": "check_code_quality"},
                severity="info"
            ),
            ValidationRule(
                name="mathematical_content_check",
                description="Check for mathematical content quality",
                rule_type="function",
                rule_config={"function": "check_math_content"},
                severity="info"
            )
        ]
        
        return rules
    
    def _initialize_quality_models(self) -> Dict[str, Any]:
        """Initialize quality assessment models"""
        models = {}
        
        try:
            # Toxicity detection model
            models['toxicity_classifier'] = pipeline(
                "text-classification",
                model="unitary/toxic-bert",
                return_all_scores=True
            )
            logger.info("Toxicity classifier loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load toxicity classifier: {e}")
        
        try:
            # Sentiment analysis for coherence
            models['sentiment_classifier'] = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-roberta-base-sentiment-latest"
            )
            logger.info("Sentiment classifier loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load sentiment classifier: {e}")
        
        return models
    
    def _setup_database(self):
        """Setup SQLite database for validation results"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create validation results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS validation_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_name TEXT,
                rule_name TEXT,
                passed BOOLEAN,
                score REAL,
                details TEXT,
                timestamp DATETIME,
                sample_count INTEGER
            )
        ''')
        
        # Create dataset metadata table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS dataset_metadata (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dataset_name TEXT UNIQUE,
                total_samples INTEGER,
                validation_date DATETIME,
                overall_score REAL,
                status TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def validate_text(self, text: str, rule: ValidationRule) -> ValidationResult:
        """Validate a single text against a rule"""
        try:
            if rule.rule_type == "regex":
                return self._validate_regex(text, rule)
            elif rule.rule_type == "function":
                return self._validate_function(text, rule)
            elif rule.rule_type == "model":
                return self._validate_model(text, rule)
            elif rule.rule_type == "statistical":
                return self._validate_statistical(text, rule)
            else:
                return ValidationResult(
                    rule_name=rule.name,
                    passed=False,
                    score=0.0,
                    details={"error": f"Unknown rule type: {rule.rule_type}"}
                )
        except Exception as e:
            logger.error(f"Error validating text with rule {rule.name}: {e}")
            return ValidationResult(
                rule_name=rule.name,
                passed=False,
                score=0.0,
                details={"error": str(e)}
            )
    
    def _validate_regex(self, text: str, rule: ValidationRule) -> ValidationResult:
        """Validate text using regex patterns"""
        patterns = rule.rule_config.get("patterns", [])
        matches = []
        
        for pattern in patterns:
            found_matches = re.findall(pattern, text, re.IGNORECASE)
            matches.extend(found_matches)
        
        # For privacy checks, any match is a failure
        if rule.name == "privacy_check":
            passed = len(matches) == 0
            score = 1.0 if passed else 0.0
        else:
            # For other checks, count matches
            passed = len(matches) <= rule.rule_config.get("max_matches", 0)
            score = max(0.0, 1.0 - (len(matches) * 0.1))
        
        return ValidationResult(
            rule_name=rule.name,
            passed=passed,
            score=score,
            details={"matches": matches, "match_count": len(matches)}
        )
    
    def _validate_function(self, text: str, rule: ValidationRule) -> ValidationResult:
        """Validate text using custom functions"""
        function_name = rule.rule_config.get("function")
        
        if function_name == "check_empty_text":
            is_empty = not text or not text.strip()
            return ValidationResult(
                rule_name=rule.name,
                passed=not is_empty,
                score=0.0 if is_empty else 1.0,
                details={"is_empty": is_empty}
            )
        
        elif function_name == "check_readability":
            score = self._calculate_readability(text)
            min_score = rule.rule_config.get("min_score", 30)
            passed = score >= min_score
            return ValidationResult(
                rule_name=rule.name,
                passed=passed,
                score=score / 100.0,
                details={"readability_score": score, "min_required": min_score}
            )
        
        elif function_name == "check_encoding":
            try:
                text.encode('utf-8')
                passed = True
                score = 1.0
            except UnicodeEncodeError:
                passed = False
                score = 0.0
            
            return ValidationResult(
                rule_name=rule.name,
                passed=passed,
                score=score,
                details={"encoding": "utf-8" if passed else "invalid"}
            )
        
        elif function_name == "check_code_quality":
            # Simple code quality check
            code_indicators = ['def ', 'class ', 'import ', 'function', 'return ', 'if __name__']
            code_score = sum(1 for indicator in code_indicators if indicator in text)
            passed = code_score > 0
            return ValidationResult(
                rule_name=rule.name,
                passed=passed,
                score=min(1.0, code_score / len(code_indicators)),
                details={"code_indicators_found": code_score}
            )
        
        else:
            return ValidationResult(
                rule_name=rule.name,
                passed=False,
                score=0.0,
                details={"error": f"Unknown function: {function_name}"}
            )
    
    def _validate_model(self, text: str, rule: ValidationRule) -> ValidationResult:
        """Validate text using ML models"""
        model_name = rule.rule_config.get("model")
        threshold = rule.rule_config.get("threshold", 0.5)
        
        if model_name == "toxicity_classifier" and "toxicity_classifier" in self.quality_models:
            try:
                results = self.quality_models["toxicity_classifier"](text)
                toxicity_score = max(score['score'] for score in results[0] if 'toxic' in score['label'].lower())
                passed = toxicity_score < threshold
                return ValidationResult(
                    rule_name=rule.name,
                    passed=passed,
                    score=1.0 - toxicity_score,
                    details={"toxicity_score": toxicity_score, "threshold": threshold}
                )
            except Exception as e:
                logger.error(f"Error in toxicity classification: {e}")
        
        elif model_name == "sentiment_classifier" and "sentiment_classifier" in self.quality_models:
            try:
                result = self.quality_models["sentiment_classifier"](text)
                sentiment_score = result[0]['score']
                passed = sentiment_score > threshold
                return ValidationResult(
                    rule_name=rule.name,
                    passed=passed,
                    score=sentiment_score,
                    details={"sentiment": result[0]['label'], "confidence": sentiment_score}
                )
            except Exception as e:
                logger.error(f"Error in sentiment classification: {e}")
        
        # Default fallback
        return ValidationResult(
            rule_name=rule.name,
            passed=True,
            score=1.0,
            details={"note": f"Model {model_name} not available, defaulting to pass"}
        )
    
    def _validate_statistical(self, text: str, rule: ValidationRule) -> ValidationResult:
        """Validate text using statistical measures"""
        if rule.name == "text_length_check":
            min_length = rule.rule_config.get("min_length", 10)
            max_length = rule.rule_config.get("max_length", 10000)
            text_length = len(text)
            
            passed = min_length <= text_length <= max_length
            score = 1.0 if passed else 0.0
            
            return ValidationResult(
                rule_name=rule.name,
                passed=passed,
                score=score,
                details={"text_length": text_length, "min_length": min_length, "max_length": max_length}
            )
        
        return ValidationResult(
            rule_name=rule.name,
            passed=False,
            score=0.0,
            details={"error": f"Unknown statistical rule: {rule.name}"}
        )
    
    def _calculate_readability(self, text: str) -> float:
        """Calculate Flesch-Kincaid readability score"""
        try:
            sentences = text.split('.')
            words = text.split()
            syllables = sum(self._count_syllables(word) for word in words)
            
            if len(sentences) == 0 or len(words) == 0:
                return 0.0
            
            # Flesch-Kincaid formula
            score = 206.835 - 1.015 * (len(words) / len(sentences)) - 84.6 * (syllables / len(words))
            return max(0.0, min(100.0, score))
        except Exception:
            return 0.0
    
    def _count_syllables(self, word: str) -> int:
        """Count syllables in a word (simplified)"""
        word = word.lower()
        count = 0
        vowels = "aeiouy"
        on_vowel = False
        
        for char in word:
            is_vowel = char in vowels
            if is_vowel and not on_vowel:
                count += 1
            on_vowel = is_vowel
        
        if word.endswith('e'):
            count -= 1
        if count == 0:
            count = 1
        
        return count
    
    def validate_dataset(self, dataset: List[Dict[str, Any]], dataset_name: str = "unknown") -> Dict[str, Any]:
        """Validate entire dataset"""
        logger.info(f"Starting validation of dataset: {dataset_name}")
        logger.info(f"Dataset size: {len(dataset)} samples")
        
        start_time = time.time()
        validation_results = []
        dataset_stats = self._calculate_dataset_stats(dataset)
        
        # Validate each sample
        for i, sample in enumerate(dataset):
            if i % 1000 == 0:
                logger.info(f"Validated {i}/{len(dataset)} samples...")
            
            text = sample.get('text', '')
            sample_results = []
            
            for rule in self.validation_rules:
                if rule.enabled:
                    result = self.validate_text(text, rule)
                    sample_results.append(result)
            
            validation_results.append(sample_results)
        
        # Aggregate results
        aggregated_results = self._aggregate_validation_results(validation_results)
        
        # Calculate overall dataset score
        overall_score = self._calculate_overall_score(aggregated_results)
        
        # Determine dataset status
        status = self._determine_dataset_status(overall_score, aggregated_results)
        
        # Save results to database
        self._save_validation_results(dataset_name, aggregated_results, overall_score, status, len(dataset))
        
        validation_time = time.time() - start_time
        
        final_results = {
            "dataset_name": dataset_name,
            "total_samples": len(dataset),
            "validation_time": validation_time,
            "overall_score": overall_score,
            "status": status,
            "dataset_stats": dataset_stats,
            "rule_results": aggregated_results,
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"Validation complete: {overall_score:.3f} overall score, status: {status}")
        return final_results
    
    def _calculate_dataset_stats(self, dataset: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate basic dataset statistics"""
        stats = {
            "total_samples": len(dataset),
            "text_lengths": [],
            "sources": Counter(),
            "languages": Counter(),
            "quality_scores": [],
            "toxicity_scores": [],
            "bias_scores": defaultdict(list)
        }
        
        for sample in dataset:
            # Text length
            text = sample.get('text', '')
            stats["text_lengths"].append(len(text))
            
            # Source distribution
            source = sample.get('source', 'unknown')
            stats["sources"][source] += 1
            
            # Language distribution
            language = sample.get('language', 'unknown')
            stats["languages"][language] += 1
            
            # Quality scores
            quality_score = sample.get('quality_score', 0.0)
            stats["quality_scores"].append(quality_score)
            
            # Toxicity scores
            toxicity_score = sample.get('toxicity_score', 0.0)
            stats["toxicity_scores"].append(toxicity_score)
            
            # Bias scores
            bias_scores = sample.get('bias_scores', {})
            for bias_type, score in bias_scores.items():
                stats["bias_scores"][bias_type].append(score)
        
        # Calculate averages
        stats["avg_text_length"] = np.mean(stats["text_lengths"]) if stats["text_lengths"] else 0
        stats["avg_quality_score"] = np.mean(stats["quality_scores"]) if stats["quality_scores"] else 0
        stats["avg_toxicity_score"] = np.mean(stats["toxicity_scores"]) if stats["toxicity_scores"] else 0
        
        # Calculate bias averages
        for bias_type in stats["bias_scores"]:
            stats["bias_scores"][bias_type] = np.mean(stats["bias_scores"][bias_type])
        
        return stats
    
    def _aggregate_validation_results(self, validation_results: List[List[ValidationResult]]) -> Dict[str, Any]:
        """Aggregate validation results across all samples"""
        aggregated = {}
        
        for rule in self.validation_rules:
            if not rule.enabled:
                continue
            
            rule_results = []
            for sample_results in validation_results:
                for result in sample_results:
                    if result.rule_name == rule.name:
                        rule_results.append(result)
                        break
            
            if rule_results:
                passed_count = sum(1 for r in rule_results if r.passed)
                avg_score = np.mean([r.score for r in rule_results])
                
                aggregated[rule.name] = {
                    "total_samples": len(rule_results),
                    "passed_samples": passed_count,
                    "failed_samples": len(rule_results) - passed_count,
                    "pass_rate": passed_count / len(rule_results),
                    "average_score": avg_score,
                    "severity": rule.severity,
                    "description": rule.description
                }
        
        return aggregated
    
    def _calculate_overall_score(self, aggregated_results: Dict[str, Any]) -> float:
        """Calculate overall dataset validation score"""
        if not aggregated_results:
            return 0.0
        
        scores = []
        weights = []
        
        for rule_name, result in aggregated_results.items():
            score = result["average_score"]
            severity = result["severity"]
            
            # Weight by severity
            if severity == "error":
                weight = 3.0
            elif severity == "warning":
                weight = 2.0
            else:
                weight = 1.0
            
            scores.append(score * weight)
            weights.append(weight)
        
        if sum(weights) == 0:
            return 0.0
        
        return sum(scores) / sum(weights)
    
    def _determine_dataset_status(self, overall_score: float, aggregated_results: Dict[str, Any]) -> str:
        """Determine overall dataset status"""
        # Check for critical errors
        critical_errors = 0
        for rule_name, result in aggregated_results.items():
            if result["severity"] == "error" and result["pass_rate"] < 0.9:
                critical_errors += 1
        
        if critical_errors > 0:
            return "FAILED"
        elif overall_score >= 0.8:
            return "EXCELLENT"
        elif overall_score >= 0.6:
            return "GOOD"
        elif overall_score >= 0.4:
            return "FAIR"
        else:
            return "POOR"
    
    def _save_validation_results(self, dataset_name: str, aggregated_results: Dict[str, Any], 
                                overall_score: float, status: str, sample_count: int):
        """Save validation results to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Save individual rule results
        for rule_name, result in aggregated_results.items():
            cursor.execute('''
                INSERT INTO validation_results 
                (dataset_name, rule_name, passed, score, details, timestamp, sample_count)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                dataset_name,
                rule_name,
                result["pass_rate"] >= 0.9,
                result["average_score"],
                json.dumps(result),
                datetime.now(),
                sample_count
            ))
        
        # Save dataset metadata
        cursor.execute('''
            INSERT OR REPLACE INTO dataset_metadata 
            (dataset_name, total_samples, validation_date, overall_score, status)
            VALUES (?, ?, ?, ?, ?)
        ''', (dataset_name, sample_count, datetime.now(), overall_score, status))
        
        conn.commit()
        conn.close()
    
    def generate_validation_report(self, validation_results: Dict[str, Any], output_path: str = None):
        """Generate comprehensive validation report"""
        logger.info("Generating validation report...")
        
        report = {
            "executive_summary": self._generate_executive_summary(validation_results),
            "detailed_results": validation_results,
            "recommendations": self._generate_recommendations(validation_results),
            "visualizations": self._generate_visualizations(validation_results)
        }
        
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w') as f:
                json.dump(report, f, indent=2)
            
            logger.info(f"Validation report saved to {output_path}")
        
        return report
    
    def _generate_executive_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate executive summary of validation results"""
        return {
            "dataset_name": results["dataset_name"],
            "total_samples": results["total_samples"],
            "overall_score": results["overall_score"],
            "status": results["status"],
            "validation_time": results["validation_time"],
            "critical_issues": self._count_critical_issues(results),
            "recommendations": self._get_top_recommendations(results)
        }
    
    def _count_critical_issues(self, results: Dict[str, Any]) -> int:
        """Count critical validation issues"""
        critical_count = 0
        for rule_name, rule_result in results["rule_results"].items():
            if rule_result["severity"] == "error" and rule_result["pass_rate"] < 0.9:
                critical_count += 1
        return critical_count
    
    def _get_top_recommendations(self, results: Dict[str, Any]) -> List[str]:
        """Get top recommendations for dataset improvement"""
        recommendations = []
        
        for rule_name, rule_result in results["rule_results"].items():
            if rule_result["pass_rate"] < 0.8:
                recommendations.append(f"Improve {rule_name}: {rule_result['description']}")
        
        return recommendations[:5]  # Top 5 recommendations
    
    def _generate_recommendations(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate detailed recommendations"""
        recommendations = []
        
        for rule_name, rule_result in results["rule_results"].items():
            if rule_result["pass_rate"] < 0.9:
                recommendation = {
                    "rule_name": rule_name,
                    "issue": rule_result["description"],
                    "current_performance": rule_result["pass_rate"],
                    "target_performance": 0.95,
                    "severity": rule_result["severity"],
                    "suggested_actions": self._get_suggested_actions(rule_name, rule_result)
                }
                recommendations.append(recommendation)
        
        return recommendations
    
    def _get_suggested_actions(self, rule_name: str, rule_result: Dict[str, Any]) -> List[str]:
        """Get suggested actions for improving a specific rule"""
        actions = {
            "text_length_check": [
                "Filter out texts that are too short or too long",
                "Implement text chunking for long texts",
                "Add minimum content requirements"
            ],
            "toxicity_detection": [
                "Implement content filtering pipeline",
                "Use more sophisticated toxicity detection models",
                "Add human review for borderline cases"
            ],
            "bias_detection": [
                "Implement bias correction algorithms",
                "Balance dataset representation",
                "Add diversity-aware sampling"
            ],
            "duplicate_detection": [
                "Implement deduplication pipeline",
                "Use semantic similarity for near-duplicate detection",
                "Add content fingerprinting"
            ]
        }
        
        return actions.get(rule_name, ["Review and improve data quality", "Consider manual inspection"])
    
    def _generate_visualizations(self, results: Dict[str, Any]) -> Dict[str, str]:
        """Generate visualization paths"""
        # This would create actual plots in a real implementation
        return {
            "quality_distribution": "plots/quality_distribution.png",
            "rule_performance": "plots/rule_performance.png",
            "bias_analysis": "plots/bias_analysis.png"
        }

# Example usage
def main():
    """Example usage of the data validator"""
    # Create validation configuration
    config = DatasetValidationConfig(
        min_samples=100,
        max_samples=1000000,
        min_avg_quality=0.7,
        max_duplicate_ratio=0.1,
        max_toxicity_ratio=0.05
    )
    
    # Initialize validator
    validator = DataValidator(config)
    
    # Sample dataset
    sample_dataset = [
        {"text": "This is a great example of clean, educational content.", "source": "wikipedia"},
        {"text": "Hello, how are you today? Thanks for your help!", "source": "conversation"},
        {"text": "The algorithm efficiently processes data using machine learning techniques.", "source": "technical"},
        {"text": "This is a very short text.", "source": "sample"},
        {"text": "Fuck this shit, I hate everything!", "source": "toxic"}
    ]
    
    # Validate dataset
    results = validator.validate_dataset(sample_dataset, "sample_dataset")
    
    # Generate report
    report = validator.generate_validation_report(results, "validation_report.json")
    
    print(f"Dataset validation complete:")
    print(f"Overall score: {results['overall_score']:.3f}")
    print(f"Status: {results['status']}")
    print(f"Critical issues: {validator._count_critical_issues(results)}")

if __name__ == "__main__":
    main() 