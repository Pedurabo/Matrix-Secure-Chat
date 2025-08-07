#!/usr/bin/env python3
"""
Recommended Stack Implementation for Secure Chat AI
LLaMA 3 / Mistral / Mixtral / GPT-J + Hugging Face + DeepSpeed + LoRA
FastAPI + Docker + Kubernetes + Next.js + Tailwind CSS
Pinecone/FAISS + Moderation API
"""

import os
import sys
import json
import torch
import numpy as np
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from pathlib import Path
import logging
from loguru import logger
import asyncio
import aiohttp
from datetime import datetime

# AI/ML imports
from transformers import (
    AutoTokenizer, AutoModelForCausalLM, TrainingArguments, Trainer,
    BitsAndBytesConfig, pipeline, TextGenerationPipeline
)
from peft import LoraConfig, get_peft_model, TaskType
import accelerate
from accelerate import Accelerator
import deepspeed
from deepspeed.runtime.zero.stage3 import DeepSpeedZeroOptimizer

# Vector database
try:
    import pinecone
    PINECONE_AVAILABLE = True
except ImportError:
    PINECONE_AVAILABLE = False
    logger.warning("Pinecone not available, using FAISS")

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False
    logger.warning("FAISS not available")

# Web framework
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
import uvicorn

# Moderation
import re
import openai
from transformers import pipeline as hf_pipeline

@dataclass
class ModelConfig:
    """Configuration for different model types"""
    name: str
    model_id: str
    max_length: int = 2048
    temperature: float = 0.7
    top_p: float = 0.9
    top_k: int = 50
    repetition_penalty: float = 1.1
    use_4bit: bool = True
    use_lora: bool = True
    lora_r: int = 16
    lora_alpha: int = 32
    lora_dropout: float = 0.1

class RecommendedModelStack:
    """Main class for the recommended model stack"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.models = {}
        self.tokenizers = {}
        self.current_model = None
        self.vector_store = None
        self.moderation_pipeline = None
        
        # Initialize components
        self._initialize_models()
        self._initialize_vector_store()
        self._initialize_moderation()
        
        logger.info("Recommended model stack initialized")
    
    def _initialize_models(self):
        """Initialize different model types"""
        model_configs = {
            "llama3": ModelConfig(
                name="LLaMA 3",
                model_id="meta-llama/Llama-3-8B-Instruct",
                max_length=4096
            ),
            "mistral": ModelConfig(
                name="Mistral",
                model_id="mistralai/Mistral-7B-Instruct-v0.2",
                max_length=8192
            ),
            "mixtral": ModelConfig(
                name="Mixtral",
                model_id="mistralai/Mixtral-8x7B-Instruct-v0.1",
                max_length=32768
            ),
            "gptj": ModelConfig(
                name="GPT-J",
                model_id="EleutherAI/gpt-j-6B",
                max_length=2048
            )
        }
        
        # Load the specified model
        model_type = self.config.get('model_type', 'mistral')
        if model_type not in model_configs:
            logger.warning(f"Model type {model_type} not found, using mistral")
            model_type = 'mistral'
        
        model_config = model_configs[model_type]
        self.current_model = model_type
        
        logger.info(f"Loading {model_config.name} model...")
        
        try:
            # Load tokenizer
            self.tokenizers[model_type] = AutoTokenizer.from_pretrained(
                model_config.model_id,
                trust_remote_code=True
            )
            
            # Add padding token if not present
            if self.tokenizers[model_type].pad_token is None:
                self.tokenizers[model_type].pad_token = self.tokenizers[model_type].eos_token
            
            # Load model with quantization
            if model_config.use_4bit:
                quantization_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_use_double_quant=True
                )
            else:
                quantization_config = None
            
            self.models[model_type] = AutoModelForCausalLM.from_pretrained(
                model_config.model_id,
                quantization_config=quantization_config,
                torch_dtype=torch.float16,
                device_map="auto",
                trust_remote_code=True
            )
            
            # Apply LoRA if enabled
            if model_config.use_lora:
                self._apply_lora(model_type, model_config)
            
            logger.info(f"{model_config.name} model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load {model_config.name} model: {e}")
            # Fallback to a smaller model
            self._load_fallback_model()
    
    def _apply_lora(self, model_type: str, config: ModelConfig):
        """Apply LoRA to the model"""
        try:
            lora_config = LoraConfig(
                task_type=TaskType.CAUSAL_LM,
                inference_mode=False,
                r=config.lora_r,
                lora_alpha=config.lora_alpha,
                lora_dropout=config.lora_dropout,
                target_modules=["q_proj", "v_proj", "k_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
            )
            
            self.models[model_type] = get_peft_model(self.models[model_type], lora_config)
            logger.info(f"LoRA applied to {config.name} model")
            
        except Exception as e:
            logger.warning(f"Failed to apply LoRA: {e}")
    
    def _load_fallback_model(self):
        """Load a fallback model if main model fails"""
        try:
            logger.info("Loading fallback model (GPT-2)...")
            
            self.tokenizers['fallback'] = AutoTokenizer.from_pretrained("gpt2")
            self.tokenizers['fallback'].pad_token = self.tokenizers['fallback'].eos_token
            
            self.models['fallback'] = AutoModelForCausalLM.from_pretrained(
                "gpt2",
                torch_dtype=torch.float16,
                device_map="auto"
            )
            
            self.current_model = 'fallback'
            logger.info("Fallback model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load fallback model: {e}")
            raise
    
    def _initialize_vector_store(self):
        """Initialize vector store (Pinecone or FAISS)"""
        vector_config = self.config.get('vector_store', {})
        vector_type = vector_config.get('type', 'faiss')
        
        if vector_type == 'pinecone' and PINECONE_AVAILABLE:
            self._initialize_pinecone(vector_config)
        elif FAISS_AVAILABLE:
            self._initialize_faiss(vector_config)
        else:
            logger.warning("No vector store available, using simple memory")
            self.vector_store = SimpleVectorStore()
    
    def _initialize_pinecone(self, config: Dict[str, Any]):
        """Initialize Pinecone vector store"""
        try:
            api_key = config.get('api_key')
            environment = config.get('environment', 'us-east1-gcp')
            index_name = config.get('index_name', 'secure-chat-ai')
            
            pinecone.init(api_key=api_key, environment=environment)
            
            # Create index if it doesn't exist
            if index_name not in pinecone.list_indexes():
                pinecone.create_index(
                    name=index_name,
                    dimension=config.get('dimension', 768),
                    metric='cosine'
                )
            
            self.vector_store = pinecone.Index(index_name)
            logger.info("Pinecone vector store initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize Pinecone: {e}")
            self._initialize_faiss(config)
    
    def _initialize_faiss(self, config: Dict[str, Any]):
        """Initialize FAISS vector store"""
        try:
            dimension = config.get('dimension', 768)
            self.vector_store = faiss.IndexFlatIP(dimension)
            self.vector_store_metadata = []
            logger.info("FAISS vector store initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize FAISS: {e}")
            self.vector_store = SimpleVectorStore()
    
    def _initialize_moderation(self):
        """Initialize moderation pipeline"""
        moderation_config = self.config.get('moderation', {})
        moderation_type = moderation_config.get('type', 'custom')
        
        if moderation_type == 'openai':
            self._initialize_openai_moderation(moderation_config)
        else:
            self._initialize_custom_moderation(moderation_config)
    
    def _initialize_openai_moderation(self, config: Dict[str, Any]):
        """Initialize OpenAI moderation"""
        try:
            openai.api_key = config.get('api_key')
            self.moderation_pipeline = "openai"
            logger.info("OpenAI moderation initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI moderation: {e}")
            self._initialize_custom_moderation(config)
    
    def _initialize_custom_moderation(self, config: Dict[str, Any]):
        """Initialize custom moderation pipeline"""
        try:
            # Load toxicity detection model
            self.moderation_pipeline = hf_pipeline(
                "text-classification",
                model="unitary/toxic-bert",
                device=0 if torch.cuda.is_available() else -1
            )
            logger.info("Custom moderation pipeline initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize custom moderation: {e}")
            self.moderation_pipeline = None
    
    def generate_response(self, prompt: str, user_id: str = None, **kwargs) -> Dict[str, Any]:
        """Generate response using the current model"""
        try:
            # Moderation check
            moderation_result = self._check_moderation(prompt)
            if not moderation_result['safe']:
                return {
                    'success': False,
                    'error': 'Content flagged by moderation',
                    'moderation': moderation_result
                }
            
            # Get model and tokenizer
            model = self.models[self.current_model]
            tokenizer = self.tokenizers[self.current_model]
            
            # Prepare input
            inputs = tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=model.config.max_position_embeddings - 100
            )
            
            # Move to device
            if torch.cuda.is_available():
                inputs = {k: v.cuda() for k, v in inputs.items()}
            
            # Generate response
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=kwargs.get('max_new_tokens', 100),
                    temperature=kwargs.get('temperature', 0.7),
                    top_p=kwargs.get('top_p', 0.9),
                    top_k=kwargs.get('top_k', 50),
                    repetition_penalty=kwargs.get('repetition_penalty', 1.1),
                    do_sample=True,
                    pad_token_id=tokenizer.eos_token_id
                )
            
            # Decode response
            response_text = tokenizer.decode(outputs[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True)
            
            # Store in vector database
            if user_id:
                self._store_in_vector_db(prompt, response_text, user_id)
            
            return {
                'success': True,
                'response': response_text,
                'model': self.current_model,
                'moderation': moderation_result,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Generation error: {e}")
            return {
                'success': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def _check_moderation(self, text: str) -> Dict[str, Any]:
        """Check text for moderation"""
        try:
            if self.moderation_pipeline == "openai":
                return self._check_openai_moderation(text)
            elif self.moderation_pipeline is not None:
                return self._check_custom_moderation(text)
            else:
                return self._check_regex_moderation(text)
                
        except Exception as e:
            logger.error(f"Moderation check error: {e}")
            return {'safe': True, 'confidence': 0.0, 'flags': []}
    
    def _check_openai_moderation(self, text: str) -> Dict[str, Any]:
        """Check using OpenAI moderation API"""
        try:
            response = openai.Moderation.create(input=text)
            result = response.results[0]
            
            return {
                'safe': not result.flagged,
                'confidence': result.categories,
                'flags': [k for k, v in result.categories.items() if v]
            }
        except Exception as e:
            logger.error(f"OpenAI moderation error: {e}")
            return {'safe': True, 'confidence': 0.0, 'flags': []}
    
    def _check_custom_moderation(self, text: str) -> Dict[str, Any]:
        """Check using custom moderation pipeline"""
        try:
            result = self.moderation_pipeline(text)
            
            # Check if any toxic labels are detected
            toxic_labels = ['toxic', 'severe_toxic', 'obscene', 'threat', 'insult', 'identity_hate']
            flags = [label for label in toxic_labels if any(label in str(r).lower() for r in result)]
            
            return {
                'safe': len(flags) == 0,
                'confidence': result,
                'flags': flags
            }
        except Exception as e:
            logger.error(f"Custom moderation error: {e}")
            return {'safe': True, 'confidence': 0.0, 'flags': []}
    
    def _check_regex_moderation(self, text: str) -> Dict[str, Any]:
        """Check using regex patterns"""
        try:
            # Simple regex patterns for basic moderation
            patterns = [
                r'\b(kill|murder|suicide|bomb|terrorist)\b',
                r'\b(fuck|shit|bitch|asshole)\b',
                r'\b(hitler|nazi|racist)\b'
            ]
            
            flags = []
            for pattern in patterns:
                if re.search(pattern, text.lower()):
                    flags.append(pattern)
            
            return {
                'safe': len(flags) == 0,
                'confidence': 0.8 if len(flags) > 0 else 0.9,
                'flags': flags
            }
        except Exception as e:
            logger.error(f"Regex moderation error: {e}")
            return {'safe': True, 'confidence': 0.0, 'flags': []}
    
    def _store_in_vector_db(self, prompt: str, response: str, user_id: str):
        """Store conversation in vector database"""
        try:
            if self.vector_store is None:
                return
            
            # Create embedding (simplified - in production use proper embedding model)
            embedding = self._create_embedding(prompt + " " + response)
            
            if isinstance(self.vector_store, pinecone.Index):
                # Pinecone
                self.vector_store.upsert(
                    vectors=[{
                        'id': f"{user_id}_{datetime.now().timestamp()}",
                        'values': embedding.tolist(),
                        'metadata': {
                            'prompt': prompt,
                            'response': response,
                            'user_id': user_id,
                            'timestamp': datetime.now().isoformat()
                        }
                    }]
                )
            elif hasattr(self.vector_store, 'add'):
                # FAISS
                self.vector_store.add(embedding.reshape(1, -1))
                self.vector_store_metadata.append({
                    'prompt': prompt,
                    'response': response,
                    'user_id': user_id,
                    'timestamp': datetime.now().isoformat()
                })
            
        except Exception as e:
            logger.error(f"Vector store error: {e}")
    
    def _create_embedding(self, text: str) -> np.ndarray:
        """Create embedding for text (simplified)"""
        # In production, use a proper embedding model like sentence-transformers
        # For now, create a simple hash-based embedding
        import hashlib
        
        hash_obj = hashlib.md5(text.encode())
        hash_bytes = hash_obj.digest()
        
        # Convert to 768-dimensional vector
        embedding = np.zeros(768)
        for i, byte in enumerate(hash_bytes):
            embedding[i % 768] += byte / 255.0
        
        return embedding / np.linalg.norm(embedding)
    
    def search_memory(self, query: str, user_id: str = None, limit: int = 5) -> List[Dict[str, Any]]:
        """Search memory using vector database"""
        try:
            if self.vector_store is None:
                return []
            
            query_embedding = self._create_embedding(query)
            
            if isinstance(self.vector_store, pinecone.Index):
                # Pinecone search
                results = self.vector_store.query(
                    vector=query_embedding.tolist(),
                    top_k=limit,
                    include_metadata=True
                )
                
                return [
                    {
                        'prompt': match.metadata.get('prompt', ''),
                        'response': match.metadata.get('response', ''),
                        'user_id': match.metadata.get('user_id', ''),
                        'score': match.score,
                        'timestamp': match.metadata.get('timestamp', '')
                    }
                    for match in results.matches
                ]
            elif hasattr(self.vector_store, 'search'):
                # FAISS search
                scores, indices = self.vector_store.search(query_embedding.reshape(1, -1), limit)
                
                return [
                    {
                        'prompt': self.vector_store_metadata[idx]['prompt'],
                        'response': self.vector_store_metadata[idx]['response'],
                        'user_id': self.vector_store_metadata[idx]['user_id'],
                        'score': float(scores[0][i]),
                        'timestamp': self.vector_store_metadata[idx]['timestamp']
                    }
                    for i, idx in enumerate(indices[0])
                ]
            
        except Exception as e:
            logger.error(f"Memory search error: {e}")
            return []

class SimpleVectorStore:
    """Simple in-memory vector store for fallback"""
    
    def __init__(self):
        self.memories = []
    
    def add(self, embedding, metadata=None):
        self.memories.append({'embedding': embedding, 'metadata': metadata})
    
    def search(self, query_embedding, limit=5):
        # Simple cosine similarity search
        scores = []
        for memory in self.memories:
            score = np.dot(query_embedding.flatten(), memory['embedding'].flatten())
            scores.append((score, memory))
        
        scores.sort(key=lambda x: x[0], reverse=True)
        return scores[:limit]

# FastAPI Models
class ChatRequest(BaseModel):
    prompt: str = Field(..., description="User prompt")
    user_id: Optional[str] = Field(None, description="User ID")
    max_new_tokens: int = Field(100, description="Maximum new tokens to generate")
    temperature: float = Field(0.7, description="Generation temperature")
    top_p: float = Field(0.9, description="Top-p sampling")
    top_k: int = Field(50, description="Top-k sampling")
    repetition_penalty: float = Field(1.1, description="Repetition penalty")

class ChatResponse(BaseModel):
    success: bool
    response: Optional[str] = None
    error: Optional[str] = None
    model: Optional[str] = None
    moderation: Optional[Dict[str, Any]] = None
    timestamp: str

class MemorySearchRequest(BaseModel):
    query: str = Field(..., description="Search query")
    user_id: Optional[str] = Field(None, description="User ID")
    limit: int = Field(5, description="Maximum results")

# FastAPI Application
app = FastAPI(
    title="Secure Chat AI - Recommended Stack",
    description="Advanced AI chat system with LLaMA 3, Mistral, Mixtral, GPT-J",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model stack
model_stack = None

@app.on_event("startup")
async def startup_event():
    """Initialize the model stack on startup"""
    global model_stack
    
    # Load configuration
    config = {
        'model_type': 'mistral',  # or 'llama3', 'mixtral', 'gptj'
        'vector_store': {
            'type': 'faiss',  # or 'pinecone'
            'dimension': 768
        },
        'moderation': {
            'type': 'custom'  # or 'openai'
        }
    }
    
    model_stack = RecommendedModelStack(config)
    logger.info("FastAPI application started with model stack")

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Generate chat response"""
    if model_stack is None:
        raise HTTPException(status_code=503, detail="Model stack not initialized")
    
    result = model_stack.generate_response(
        prompt=request.prompt,
        user_id=request.user_id,
        max_new_tokens=request.max_new_tokens,
        temperature=request.temperature,
        top_p=request.top_p,
        top_k=request.top_k,
        repetition_penalty=request.repetition_penalty
    )
    
    return ChatResponse(**result)

@app.post("/search")
async def search_memory(request: MemorySearchRequest):
    """Search conversation memory"""
    if model_stack is None:
        raise HTTPException(status_code=503, detail="Model stack not initialized")
    
    results = model_stack.search_memory(
        query=request.query,
        user_id=request.user_id,
        limit=request.limit
    )
    
    return {"results": results}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model": model_stack.current_model if model_stack else None,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/models")
async def list_models():
    """List available models"""
    return {
        "current_model": model_stack.current_model if model_stack else None,
        "available_models": list(model_stack.models.keys()) if model_stack else []
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 