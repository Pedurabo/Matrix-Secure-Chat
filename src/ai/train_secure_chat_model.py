#!/usr/bin/env python3
"""
Secure Chat AI Model Training Script
Comprehensive training pipeline integrating all data sources and ethical AI features
"""

import os
import sys
import json
import asyncio
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
import numpy as np
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import logging
from loguru import logger
import argparse
import pickle
import gzip
from transformers import (
    AutoTokenizer, AutoModelForCausalLM, TrainingArguments, Trainer,
    DataCollatorForLanguageModeling, get_linear_schedule_with_warmup
)
from datasets import Dataset, DatasetDict
import wandb
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt
import seaborn as sns
import time

# Add the project root to the path
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.ai.data_integration import DataIntegrationPipeline
from src.ai.data_preprocessor import DataPreprocessor, PreprocessingConfig
from src.ai.ml_training_pipeline import MLTrainingPipeline, TrainingConfig

@dataclass
class SecureChatTrainingConfig:
    """Configuration for Secure Chat AI training"""
    # Data sources to use
    data_sources: List[str] = None  # None means use all
    
    # Preprocessing configuration
    preprocessing: PreprocessingConfig = None
    
    # Training configuration
    training: TrainingConfig = None
    
    # Model configuration
    model_name: str = "gpt2"
    model_size: str = "medium"
    
    # Output configuration
    output_dir: str = "models/secure_chat_ai"
    experiment_name: str = "secure_chat_ai_training"
    
    # Logging configuration
    enable_wandb: bool = False
    log_level: str = "INFO"
    
    # Hardware configuration
    device: str = "auto"
    num_workers: int = 4
    
    # Ethical AI configuration
    enable_safety_training: bool = True
    enable_bias_correction: bool = True
    enable_content_filtering: bool = True

class SecureChatTrainer:
    """Complete Secure Chat AI training pipeline"""
    
    def __init__(self, config: SecureChatTrainingConfig):
        self.config = config
        
        # Setup logging
        self._setup_logging()
        
        # Setup output directory
        self.output_dir = Path(config.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize components
        self.data_pipeline = None
        self.preprocessor = None
        self.ml_pipeline = None
        
        # Training state
        self.training_history = []
        self.best_model_path = None
        
        logger.info("Secure Chat AI Trainer initialized")
    
    def _setup_logging(self):
        """Setup logging configuration"""
        # Remove default handler
        logger.remove()
        
        # Add console handler
        logger.add(
            sys.stdout,
            level=self.config.log_level,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
        )
        
        # Add file handler
        log_file = f"logs/secure_chat_training_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        logger.add(
            log_file,
            level=self.config.log_level,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            rotation="1 day",
            retention="30 days"
        )
    
    async def setup_data_pipeline(self):
        """Setup data integration pipeline"""
        logger.info("Setting up data integration pipeline...")
        
        self.data_pipeline = DataIntegrationPipeline()
        
        # Configure data sources
        if self.config.data_sources:
            for source_name in self.config.data_sources:
                if source_name in self.data_pipeline.data_sources:
                    self.data_pipeline.data_sources[source_name].enabled = True
                else:
                    logger.warning(f"Unknown data source: {source_name}")
        
        logger.info("Data integration pipeline setup complete")
    
    def setup_preprocessor(self):
        """Setup data preprocessor"""
        logger.info("Setting up data preprocessor...")
        
        if self.config.preprocessing is None:
            self.config.preprocessing = PreprocessingConfig(
                min_text_length=50,
                max_text_length=5000,
                quality_threshold=0.7,
                profanity_filter=True,
                toxicity_detection=True,
                bias_detection=True
            )
        
        self.preprocessor = DataPreprocessor(self.config.preprocessing)
        logger.info("Data preprocessor setup complete")
    
    def setup_ml_pipeline(self):
        """Setup machine learning pipeline"""
        logger.info("Setting up ML training pipeline...")
        
        if self.config.training is None:
            self.config.training = TrainingConfig(
                model_name=self.config.model_name,
                batch_size=8,
                num_epochs=3,
                learning_rate=5e-5,
                enable_safety_training=self.config.enable_safety_training,
                output_dir=self.config.output_dir,
                experiment_name=self.config.experiment_name
            )
        
        self.ml_pipeline = MLTrainingPipeline(self.config.training)
        self.ml_pipeline.setup_model_and_tokenizer()
        
        logger.info("ML training pipeline setup complete")
    
    async def run_data_integration(self) -> List[Dict[str, Any]]:
        """Run data integration pipeline"""
        logger.info("Starting data integration...")
        
        # Integrate all enabled data sources
        data = await self.data_pipeline.integrate_all_sources(self.config.data_sources)
        
        # Save integration report
        self.data_pipeline.save_integration_report()
        
        logger.info(f"Data integration complete: {len(data)} samples")
        return data
    
    def run_preprocessing(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Run data preprocessing"""
        logger.info("Starting data preprocessing...")
        
        # Extract texts for preprocessing
        texts = [item.get('text', '') for item in data]
        
        # Preprocess dataset
        processed_data, stats = self.preprocessor.preprocess_dataset(data)
        
        # Save preprocessing statistics
        stats_path = self.output_dir / "preprocessing_stats.json"
        self.preprocessor.save_preprocessing_stats(stats, str(stats_path))
        
        logger.info(f"Data preprocessing complete: {len(processed_data)} valid samples")
        return processed_data
    
    def prepare_training_data(self, processed_data: List[Dict[str, Any]]) -> Tuple[Dataset, Dataset, Dataset]:
        """Prepare data for training"""
        logger.info("Preparing training data...")
        
        # Extract valid texts
        valid_texts = [item['text'] for item in processed_data if item.get('is_valid', False)]
        
        # Create dataset splits
        train_dataset, val_dataset, test_dataset = self.ml_pipeline.prepare_dataset(valid_texts)
        
        logger.info(f"Training data prepared: Train={len(train_dataset)}, Val={len(val_dataset)}, Test={len(test_dataset)}")
        return train_dataset, val_dataset, test_dataset
    
    def train_model(self, train_dataset: Dataset, val_dataset: Dataset) -> Dict[str, Any]:
        """Train the model"""
        logger.info("Starting model training...")
        
        # Setup training components
        train_loader, val_loader, optimizer, scheduler = self.ml_pipeline.setup_training(train_dataset, val_dataset)
        
        # Train model
        training_results = self.ml_pipeline.train(train_loader, val_loader, optimizer, scheduler)
        
        # Save best model
        self.best_model_path = self.output_dir / "best_model"
        self.ml_pipeline.save_model("best_model")
        
        logger.info("Model training complete")
        return training_results
    
    def evaluate_model(self, test_dataset: Dataset) -> Dict[str, float]:
        """Evaluate the trained model"""
        logger.info("Evaluating model...")
        
        test_metrics = self.ml_pipeline.evaluate_model(test_dataset)
        
        # Save evaluation results
        eval_path = self.output_dir / "evaluation_results.json"
        with open(eval_path, 'w') as f:
            json.dump(test_metrics, f, indent=2)
        
        logger.info(f"Model evaluation complete: {test_metrics}")
        return test_metrics
    
    def create_training_report(self, training_results: Dict[str, Any], 
                              evaluation_results: Dict[str, float]) -> Dict[str, Any]:
        """Create comprehensive training report"""
        logger.info("Creating training report...")
        
        # Get integration statistics
        integration_stats = self.data_pipeline.get_integration_statistics()
        
        # Create comprehensive report
        report = {
            "experiment_info": {
                "name": self.config.experiment_name,
                "timestamp": datetime.now().isoformat(),
                "model_name": self.config.model_name,
                "data_sources": self.config.data_sources or list(self.data_pipeline.data_sources.keys())
            },
            "data_integration": {
                "statistics": integration_stats,
                "sources_used": len([s for s in self.data_pipeline.data_sources.values() if s.enabled])
            },
            "preprocessing": {
                "config": self.config.preprocessing.__dict__,
                "statistics": "See preprocessing_stats.json"
            },
            "training": {
                "config": self.config.training.__dict__,
                "results": training_results,
                "best_model_path": str(self.best_model_path) if self.best_model_path else None
            },
            "evaluation": {
                "test_metrics": evaluation_results,
                "model_performance": {
                    "best_val_loss": training_results.get('best_val_loss', float('inf')),
                    "final_test_loss": evaluation_results.get('test_loss', 0.0)
                }
            },
            "ethical_ai": {
                "safety_training_enabled": self.config.enable_safety_training,
                "bias_correction_enabled": self.config.enable_bias_correction,
                "content_filtering_enabled": self.config.enable_content_filtering
            },
            "system_info": {
                "device_used": str(self.ml_pipeline.trainer.device) if self.ml_pipeline.trainer else "unknown",
                "torch_version": torch.__version__,
                "cuda_available": torch.cuda.is_available()
            }
        }
        
        # Save report
        report_path = self.output_dir / "training_report.json"
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"Training report saved to {report_path}")
        return report
    
    def test_model_generation(self, test_prompts: List[str] = None) -> List[Dict[str, str]]:
        """Test model text generation"""
        logger.info("Testing model generation...")
        
        if test_prompts is None:
            test_prompts = [
                "Hello, how can I help you today?",
                "What is machine learning?",
                "How do I implement a neural network?",
                "Explain the concept of ethical AI.",
                "What are the best practices for secure coding?"
            ]
        
        generation_results = []
        
        for prompt in test_prompts:
            try:
                generated_text = self.ml_pipeline.generate_text(prompt, max_length=100)
                generation_results.append({
                    "prompt": prompt,
                    "generated": generated_text,
                    "success": True
                })
            except Exception as e:
                logger.error(f"Error generating text for prompt '{prompt}': {e}")
                generation_results.append({
                    "prompt": prompt,
                    "generated": "",
                    "success": False,
                    "error": str(e)
                })
        
        # Save generation results
        gen_path = self.output_dir / "generation_test_results.json"
        with open(gen_path, 'w') as f:
            json.dump(generation_results, f, indent=2)
        
        logger.info(f"Generation testing complete: {len(generation_results)} prompts tested")
        return generation_results
    
    async def run_complete_training(self) -> Dict[str, Any]:
        """Run the complete training pipeline"""
        logger.info("Starting complete Secure Chat AI training pipeline...")
        
        start_time = time.time()
        
        try:
            # Setup components
            await self.setup_data_pipeline()
            self.setup_preprocessor()
            self.setup_ml_pipeline()
            
            # Data integration
            data = await self.run_data_integration()
            
            # Preprocessing
            processed_data = self.run_preprocessing(data)
            
            # Prepare training data
            train_dataset, val_dataset, test_dataset = self.prepare_training_data(processed_data)
            
            # Train model
            training_results = self.train_model(train_dataset, val_dataset)
            
            # Evaluate model
            evaluation_results = self.evaluate_model(test_dataset)
            
            # Test generation
            generation_results = self.test_model_generation()
            
            # Create comprehensive report
            report = self.create_training_report(training_results, evaluation_results)
            
            # Add generation results to report
            report["generation_test"] = generation_results
            
            training_time = time.time() - start_time
            report["training_time"] = training_time
            
            logger.info(f"Complete training pipeline finished in {training_time:.2f} seconds")
            
            return report
            
        except Exception as e:
            logger.error(f"Error in training pipeline: {e}")
            raise

def create_training_config_from_args(args) -> SecureChatTrainingConfig:
    """Create training configuration from command line arguments"""
    config = SecureChatTrainingConfig()
    
    if args.data_sources:
        config.data_sources = args.data_sources.split(',')
    
    if args.model_name:
        config.model_name = args.model_name
    
    if args.output_dir:
        config.output_dir = args.output_dir
    
    if args.experiment_name:
        config.experiment_name = args.experiment_name
    
    if args.device:
        config.device = args.device
    
    if args.num_epochs:
        if config.training is None:
            config.training = TrainingConfig()
        config.training.num_epochs = args.num_epochs
    
    if args.batch_size:
        if config.training is None:
            config.training = TrainingConfig()
        config.training.batch_size = args.batch_size
    
    if args.learning_rate:
        if config.training is None:
            config.training = TrainingConfig()
        config.training.learning_rate = args.learning_rate
    
    config.enable_safety_training = not args.disable_safety
    config.enable_bias_correction = not args.disable_bias_correction
    config.enable_content_filtering = not args.disable_content_filtering
    
    return config

def main():
    """Main training script"""
    parser = argparse.ArgumentParser(description="Train Secure Chat AI Model")
    
    # Data configuration
    parser.add_argument("--data-sources", type=str, 
                       help="Comma-separated list of data sources to use")
    parser.add_argument("--model-name", type=str, default="gpt2",
                       help="Base model to use for training")
    
    # Training configuration
    parser.add_argument("--output-dir", type=str, default="models/secure_chat_ai",
                       help="Output directory for models and reports")
    parser.add_argument("--experiment-name", type=str, default="secure_chat_ai_training",
                       help="Name of the training experiment")
    parser.add_argument("--num-epochs", type=int, default=3,
                       help="Number of training epochs")
    parser.add_argument("--batch-size", type=int, default=8,
                       help="Training batch size")
    parser.add_argument("--learning-rate", type=float, default=5e-5,
                       help="Learning rate")
    
    # Hardware configuration
    parser.add_argument("--device", type=str, default="auto",
                       help="Device to use for training (auto, cpu, cuda)")
    
    # Ethical AI configuration
    parser.add_argument("--disable-safety", action="store_true",
                       help="Disable safety training")
    parser.add_argument("--disable-bias-correction", action="store_true",
                       help="Disable bias correction")
    parser.add_argument("--disable-content-filtering", action="store_true",
                       help="Disable content filtering")
    
    # Logging configuration
    parser.add_argument("--log-level", type=str, default="INFO",
                       choices=["DEBUG", "INFO", "WARNING", "ERROR"],
                       help="Logging level")
    
    args = parser.parse_args()
    
    # Create configuration
    config = create_training_config_from_args(args)
    config.log_level = args.log_level
    
    # Initialize trainer
    trainer = SecureChatTrainer(config)
    
    # Run training
    try:
        report = asyncio.run(trainer.run_complete_training())
        
        print("\n" + "="*60)
        print("SECURE CHAT AI TRAINING COMPLETE!")
        print("="*60)
        print(f"Model saved to: {trainer.best_model_path}")
        print(f"Training report: {trainer.output_dir}/training_report.json")
        print(f"Total training time: {report.get('training_time', 0):.2f} seconds")
        print(f"Final test loss: {report.get('evaluation', {}).get('test_metrics', {}).get('test_loss', 'N/A')}")
        print("="*60)
        
    except Exception as e:
        logger.error(f"Training failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 