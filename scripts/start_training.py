#!/usr/bin/env python3
"""
Start Secure Chat AI Training Script
Simple script to launch the comprehensive training pipeline
"""

import sys
import os
from pathlib import Path

# Add the project root to the path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from src.ai.train_secure_chat_model import main as train_main

def main():
    """Start the training process"""
    print("🚀 Starting Secure Chat AI Training Pipeline")
    print("=" * 60)
    
    # Set default arguments for quick start
    sys.argv = [
        "train_secure_chat_model.py",
        "--data-sources", "wikipedia,bookscorpus,github,stackexchange,reddit,custom",
        "--model-name", "gpt2",
        "--num-epochs", "2",
        "--batch-size", "4",
        "--learning-rate", "5e-5",
        "--output-dir", "models/secure_chat_ai",
        "--experiment-name", "secure_chat_ai_v1",
        "--log-level", "INFO"
    ]
    
    try:
        train_main()
    except KeyboardInterrupt:
        print("\n⚠️ Training interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Training failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 