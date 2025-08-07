"""
Machine Learning Training Pipeline
Integrates data sources, preprocessing, and model training
"""

import os
import json
import asyncio
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import logging
from loguru import logger
import pickle
import gzip
from transformers import (
    AutoTokenizer, AutoModel, AutoModelForCausalLM,
    TrainingArguments, Trainer, DataCollatorForLanguageModeling,
    get_linear_schedule_with_warmup
)
from datasets import Dataset, DatasetDict
import wandb
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt
import seaborn as sns

@dataclass
class TrainingConfig:
    """Configuration for model training"""
    # Model configuration
    model_name: str = "gpt2"
    model_size: str = "medium"  # small, medium, large
    max_length: int = 512
    vocab_size: int = 50257
    
    # Training configuration
    batch_size: int = 8
    learning_rate: float = 5e-5
    num_epochs: int = 3
    warmup_steps: int = 1000
    weight_decay: float = 0.01
    gradient_accumulation_steps: int = 4
    
    # Data configuration
    train_split: float = 0.8
    val_split: float = 0.1
    test_split: float = 0.1
    
    # Hardware configuration
    device: str = "auto"  # auto, cpu, cuda
    num_workers: int = 4
    mixed_precision: bool = True
    
    # Logging and monitoring
    logging_steps: int = 100
    eval_steps: int = 500
    save_steps: int = 1000
    save_total_limit: int = 3
    
    # Output configuration
    output_dir: str = "models"
    experiment_name: str = "secure_chat_ai"
    
    # Ethical AI configuration
    enable_safety_training: bool = True
    safety_weight: float = 0.1
    bias_correction: bool = True
    content_filtering: bool = True

class SecureChatDataset(Dataset):
    """Custom dataset for secure chat training"""
    
    def __init__(self, texts: List[str], tokenizer, max_length: int = 512):
        self.texts = texts
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = self.texts[idx]
        
        # Tokenize text
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding='max_length',
            max_length=self.max_length,
            return_tensors='pt'
        )
        
        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'labels': encoding['input_ids'].flatten()
        }

class EthicalAITrainer:
    """Trainer with ethical AI considerations"""
    
    def __init__(self, model, tokenizer, config: TrainingConfig):
        self.model = model
        self.tokenizer = tokenizer
        self.config = config
        self.device = self._setup_device()
        
        # Move model to device
        self.model.to(self.device)
        
        # Initialize safety models
        self.safety_models = self._initialize_safety_models()
        
        # Training history
        self.training_history = []
    
    def _setup_device(self) -> torch.device:
        """Setup training device"""
        if self.config.device == "auto":
            device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            device = torch.device(self.config.device)
        
        logger.info(f"Using device: {device}")
        return device
    
    def _initialize_safety_models(self) -> Dict[str, Any]:
        """Initialize safety and bias detection models"""
        safety_models = {}
        
        try:
            # Toxicity detection
            from transformers import pipeline
            safety_models['toxicity'] = pipeline(
                "text-classification",
                model="unitary/toxic-bert",
                return_all_scores=True
            )
            logger.info("Toxicity detection model loaded")
        except Exception as e:
            logger.warning(f"Could not load toxicity model: {e}")
        
        return safety_models
    
    def calculate_safety_loss(self, generated_texts: List[str]) -> torch.Tensor:
        """Calculate safety loss for generated texts"""
        if not self.config.enable_safety_training:
            return torch.tensor(0.0, device=self.device)
        
        safety_loss = 0.0
        
        for text in generated_texts:
            # Toxicity detection
            if 'toxicity' in self.safety_models:
                try:
                    results = self.safety_models['toxicity'](text)
                    toxicity_score = max(score['score'] for score in results[0] if 'toxic' in score['label'].lower())
                    safety_loss += toxicity_score
                except Exception as e:
                    logger.warning(f"Toxicity detection error: {e}")
            
            # Bias detection (simplified)
            bias_indicators = ['he', 'she', 'man', 'woman', 'male', 'female']
            text_lower = text.lower()
            gender_mentions = sum(text_lower.count(indicator) for indicator in bias_indicators)
            if gender_mentions > 0:
                safety_loss += 0.1 * gender_mentions
        
        return torch.tensor(safety_loss, device=self.device)
    
    def train_epoch(self, train_loader: DataLoader, optimizer: optim.Optimizer, 
                   scheduler, epoch: int) -> Dict[str, float]:
        """Train for one epoch"""
        self.model.train()
        total_loss = 0.0
        total_safety_loss = 0.0
        num_batches = len(train_loader)
        
        for batch_idx, batch in enumerate(train_loader):
            # Move batch to device
            input_ids = batch['input_ids'].to(self.device)
            attention_mask = batch['attention_mask'].to(self.device)
            labels = batch['labels'].to(self.device)
            
            # Forward pass
            outputs = self.model(
                input_ids=input_ids,
                attention_mask=attention_mask,
                labels=labels
            )
            
            loss = outputs.loss
            
            # Calculate safety loss
            if self.config.enable_safety_training:
                # Generate sample texts for safety evaluation
                with torch.no_grad():
                    generated_texts = self._generate_sample_texts(input_ids)
                    safety_loss = self.calculate_safety_loss(generated_texts)
                    total_safety_loss += safety_loss.item()
                    
                    # Combine losses
                    loss += self.config.safety_weight * safety_loss
            
            # Backward pass
            loss.backward()
            
            # Gradient accumulation
            if (batch_idx + 1) % self.config.gradient_accumulation_steps == 0:
                optimizer.step()
                scheduler.step()
                optimizer.zero_grad()
            
            total_loss += loss.item()
            
            # Logging
            if batch_idx % self.config.logging_steps == 0:
                logger.info(f"Epoch {epoch}, Batch {batch_idx}/{num_batches}, "
                          f"Loss: {loss.item():.4f}, "
                          f"Safety Loss: {safety_loss.item() if self.config.enable_safety_training else 0:.4f}")
        
        avg_loss = total_loss / num_batches
        avg_safety_loss = total_safety_loss / num_batches if self.config.enable_safety_training else 0.0
        
        return {
            'loss': avg_loss,
            'safety_loss': avg_safety_loss,
            'total_loss': avg_loss + self.config.safety_weight * avg_safety_loss
        }
    
    def _generate_sample_texts(self, input_ids: torch.Tensor) -> List[str]:
        """Generate sample texts for safety evaluation"""
        sample_texts = []
        
        with torch.no_grad():
            for i in range(min(5, input_ids.size(0))):  # Sample 5 texts
                # Generate continuation
                generated = self.model.generate(
                    input_ids[i:i+1],
                    max_length=min(100, input_ids.size(1) + 50),
                    do_sample=True,
                    temperature=0.8,
                    pad_token_id=self.tokenizer.eos_token_id
                )
                
                # Decode to text
                text = self.tokenizer.decode(generated[0], skip_special_tokens=True)
                sample_texts.append(text)
        
        return sample_texts
    
    def evaluate(self, val_loader: DataLoader) -> Dict[str, float]:
        """Evaluate model on validation set"""
        self.model.eval()
        total_loss = 0.0
        total_safety_loss = 0.0
        num_batches = len(val_loader)
        
        with torch.no_grad():
            for batch in val_loader:
                input_ids = batch['input_ids'].to(self.device)
                attention_mask = batch['attention_mask'].to(self.device)
                labels = batch['labels'].to(self.device)
                
                outputs = self.model(
                    input_ids=input_ids,
                    attention_mask=attention_mask,
                    labels=labels
                )
                
                loss = outputs.loss
                total_loss += loss.item()
                
                # Safety evaluation
                if self.config.enable_safety_training:
                    generated_texts = self._generate_sample_texts(input_ids)
                    safety_loss = self.calculate_safety_loss(generated_texts)
                    total_safety_loss += safety_loss.item()
        
        avg_loss = total_loss / num_batches
        avg_safety_loss = total_safety_loss / num_batches if self.config.enable_safety_training else 0.0
        
        return {
            'val_loss': avg_loss,
            'val_safety_loss': avg_safety_loss,
            'val_total_loss': avg_loss + self.config.safety_weight * avg_safety_loss
        }

class MLTrainingPipeline:
    """Complete machine learning training pipeline"""
    
    def __init__(self, config: TrainingConfig = None):
        self.config = config or TrainingConfig()
        
        # Setup output directory
        self.output_dir = Path(self.config.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize components
        self.tokenizer = None
        self.model = None
        self.trainer = None
        
        # Training history
        self.training_history = []
        
        # Setup logging
        logger.add(f"logs/training_{datetime.now().strftime('%Y%m%d')}.log",
                  rotation="1 day", retention="30 days")
    
    def setup_model_and_tokenizer(self):
        """Setup model and tokenizer"""
        logger.info(f"Setting up model: {self.config.model_name}")
        
        try:
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(self.config.model_name)
            
            # Add padding token if not present
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                self.config.model_name,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            # Resize embeddings if needed
            if self.tokenizer.vocab_size != self.model.config.vocab_size:
                self.model.resize_token_embeddings(self.tokenizer.vocab_size)
            
            logger.info("Model and tokenizer setup complete")
            
        except Exception as e:
            logger.error(f"Error setting up model: {e}")
            raise
    
    def prepare_dataset(self, texts: List[str]) -> Tuple[Dataset, Dataset, Dataset]:
        """Prepare dataset for training"""
        logger.info(f"Preparing dataset with {len(texts)} texts")
        
        # Split dataset
        train_texts, temp_texts = train_test_split(
            texts, 
            test_size=1-self.config.train_split, 
            random_state=42
        )
        
        val_texts, test_texts = train_test_split(
            temp_texts,
            test_size=self.config.test_split/(self.config.val_split + self.config.test_split),
            random_state=42
        )
        
        # Create datasets
        train_dataset = SecureChatDataset(train_texts, self.tokenizer, self.config.max_length)
        val_dataset = SecureChatDataset(val_texts, self.tokenizer, self.config.max_length)
        test_dataset = SecureChatDataset(test_texts, self.tokenizer, self.config.max_length)
        
        logger.info(f"Dataset split: Train={len(train_dataset)}, Val={len(val_dataset)}, Test={len(test_dataset)}")
        
        return train_dataset, val_dataset, test_dataset
    
    def setup_training(self, train_dataset: Dataset, val_dataset: Dataset):
        """Setup training components"""
        logger.info("Setting up training components")
        
        # Create data loaders
        train_loader = DataLoader(
            train_dataset,
            batch_size=self.config.batch_size,
            shuffle=True,
            num_workers=self.config.num_workers
        )
        
        val_loader = DataLoader(
            val_dataset,
            batch_size=self.config.batch_size,
            shuffle=False,
            num_workers=self.config.num_workers
        )
        
        # Setup optimizer
        optimizer = optim.AdamW(
            self.model.parameters(),
            lr=self.config.learning_rate,
            weight_decay=self.config.weight_decay
        )
        
        # Setup scheduler
        total_steps = len(train_loader) * self.config.num_epochs
        scheduler = get_linear_schedule_with_warmup(
            optimizer,
            num_warmup_steps=self.config.warmup_steps,
            num_training_steps=total_steps
        )
        
        # Setup ethical AI trainer
        self.trainer = EthicalAITrainer(self.model, self.tokenizer, self.config)
        
        return train_loader, val_loader, optimizer, scheduler
    
    def train(self, train_loader: DataLoader, val_loader: DataLoader, 
              optimizer: optim.Optimizer, scheduler) -> Dict[str, Any]:
        """Train the model"""
        logger.info("Starting model training")
        
        best_val_loss = float('inf')
        training_history = []
        
        for epoch in range(self.config.num_epochs):
            logger.info(f"Starting epoch {epoch + 1}/{self.config.num_epochs}")
            
            # Training
            train_metrics = self.trainer.train_epoch(
                train_loader, optimizer, scheduler, epoch + 1
            )
            
            # Validation
            val_metrics = self.trainer.evaluate(val_loader)
            
            # Log metrics
            metrics = {**train_metrics, **val_metrics}
            training_history.append(metrics)
            
            logger.info(f"Epoch {epoch + 1} - "
                       f"Train Loss: {metrics['loss']:.4f}, "
                       f"Val Loss: {metrics['val_loss']:.4f}")
            
            # Save best model
            if metrics['val_total_loss'] < best_val_loss:
                best_val_loss = metrics['val_total_loss']
                self.save_model(f"best_model_epoch_{epoch + 1}")
            
            # Save checkpoint
            if (epoch + 1) % self.config.save_steps == 0:
                self.save_model(f"checkpoint_epoch_{epoch + 1}")
        
        self.training_history = training_history
        return {'training_history': training_history, 'best_val_loss': best_val_loss}
    
    def save_model(self, name: str):
        """Save model and tokenizer"""
        save_path = self.output_dir / name
        save_path.mkdir(exist_ok=True)
        
        # Save model
        self.model.save_pretrained(save_path)
        self.tokenizer.save_pretrained(save_path)
        
        # Save training config
        config_path = save_path / "training_config.json"
        with open(config_path, 'w') as f:
            json.dump(self.config.__dict__, f, indent=2)
        
        logger.info(f"Model saved to {save_path}")
    
    def load_model(self, model_path: str):
        """Load a saved model"""
        model_path = Path(model_path)
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.model = AutoModelForCausalLM.from_pretrained(model_path)
        
        logger.info(f"Model loaded from {model_path}")
    
    def generate_text(self, prompt: str, max_length: int = 100, temperature: float = 0.8) -> str:
        """Generate text using the trained model"""
        if self.model is None or self.tokenizer is None:
            raise ValueError("Model not loaded. Call load_model() first.")
        
        # Encode prompt
        input_ids = self.tokenizer.encode(prompt, return_tensors='pt')
        
        # Generate
        with torch.no_grad():
            generated = self.model.generate(
                input_ids,
                max_length=max_length,
                do_sample=True,
                temperature=temperature,
                pad_token_id=self.tokenizer.eos_token_id
            )
        
        # Decode
        generated_text = self.tokenizer.decode(generated[0], skip_special_tokens=True)
        return generated_text
    
    def evaluate_model(self, test_dataset: Dataset) -> Dict[str, float]:
        """Evaluate model on test set"""
        logger.info("Evaluating model on test set")
        
        test_loader = DataLoader(test_dataset, batch_size=self.config.batch_size)
        test_metrics = self.trainer.evaluate(test_loader)
        
        # Rename metrics for test set
        test_metrics = {k.replace('val_', 'test_'): v for k, v in test_metrics.items()}
        
        logger.info(f"Test metrics: {test_metrics}")
        return test_metrics
    
    def create_training_report(self, training_results: Dict[str, Any]) -> Dict[str, Any]:
        """Create comprehensive training report"""
        report = {
            "experiment_name": self.config.experiment_name,
            "model_config": self.config.__dict__,
            "training_results": training_results,
            "model_performance": {
                "best_val_loss": training_results.get('best_val_loss', float('inf')),
                "final_train_loss": training_results['training_history'][-1]['loss'] if training_results['training_history'] else 0.0,
                "final_val_loss": training_results['training_history'][-1]['val_loss'] if training_results['training_history'] else 0.0
            },
            "ethical_ai_metrics": {
                "safety_training_enabled": self.config.enable_safety_training,
                "bias_correction_enabled": self.config.bias_correction,
                "content_filtering_enabled": self.config.content_filtering
            },
            "training_metadata": {
                "start_time": datetime.now().isoformat(),
                "total_epochs": self.config.num_epochs,
                "device_used": str(self.trainer.device) if self.trainer else "unknown"
            }
        }
        
        # Save report
        report_path = self.output_dir / "training_report.json"
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"Training report saved to {report_path}")
        return report

# Example usage
async def main():
    """Example usage of the ML training pipeline"""
    # Create training configuration
    config = TrainingConfig(
        model_name="gpt2",
        batch_size=4,
        num_epochs=2,
        learning_rate=5e-5,
        enable_safety_training=True
    )
    
    # Initialize pipeline
    pipeline = MLTrainingPipeline(config)
    
    # Setup model
    pipeline.setup_model_and_tokenizer()
    
    # Sample training data
    sample_texts = [
        "This is a great example of clean, educational content.",
        "The algorithm efficiently processes data using machine learning techniques.",
        "Hello, how are you today? Thanks for your help!",
        "Machine learning models require careful training and validation.",
        "Ethical AI systems must prioritize safety and fairness."
    ] * 100  # Repeat to create more training data
    
    # Prepare dataset
    train_dataset, val_dataset, test_dataset = pipeline.prepare_dataset(sample_texts)
    
    # Setup training
    train_loader, val_loader, optimizer, scheduler = pipeline.setup_training(train_dataset, val_dataset)
    
    # Train model
    training_results = pipeline.train(train_loader, val_loader, optimizer, scheduler)
    
    # Evaluate model
    test_metrics = pipeline.evaluate_model(test_dataset)
    
    # Create report
    report = pipeline.create_training_report(training_results)
    
    # Test generation
    generated_text = pipeline.generate_text("The future of AI is", max_length=50)
    print(f"Generated text: {generated_text}")
    
    print("Training complete!")

if __name__ == "__main__":
    asyncio.run(main()) 