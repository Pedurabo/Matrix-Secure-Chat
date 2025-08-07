#!/usr/bin/env python3
"""
Advanced Features for Secure Chat AI
Personalization, Plugins, Voice Interface, Multilingual, Collaborative Memory
"""

import os
import sys
import json
import asyncio
import sqlite3
import hashlib
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import logging
from loguru import logger
import pickle
import base64
import threading
import queue
import time

# AI/ML imports
import torch
import numpy as np
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import speech_recognition as sr
from gtts import gTTS
import pygame
import requests
from bs4 import BeautifulSoup
import openai
import whisper

# Database and caching
import redis
from sqlalchemy import create_engine, Column, String, Text, DateTime, Float, Integer, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Web scraping and APIs
import aiohttp
import asyncio
import feedparser
import yfinance as yf
import wolframalpha

Base = declarative_base()

@dataclass
class UserProfile:
    """User profile for personalization"""
    user_id: str
    name: str
    email: str
    preferences: Dict[str, Any]
    language: str = "en"
    voice_enabled: bool = True
    theme: str = "dark"
    plugins_enabled: List[str] = None
    created_at: datetime = None
    last_active: datetime = None
    
    def __post_init__(self):
        if self.plugins_enabled is None:
            self.plugins_enabled = ["web_search", "weather", "code_interpreter"]
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.last_active is None:
            self.last_active = datetime.now()

@dataclass
class Plugin:
    """Plugin definition"""
    name: str
    description: str
    version: str
    enabled: bool = True
    config: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.config is None:
            self.config = {}

class UserProfileManager:
    """Manages user profiles and personalization"""
    
    def __init__(self, db_path: str = "data/user_profiles.db"):
        self.db_path = db_path
        self.engine = create_engine(f"sqlite:///{db_path}")
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
        
        # Create user profiles table
        self._create_tables()
    
    def _create_tables(self):
        """Create database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profiles (
                user_id TEXT PRIMARY KEY,
                name TEXT,
                email TEXT,
                preferences TEXT,
                language TEXT DEFAULT 'en',
                voice_enabled BOOLEAN DEFAULT 1,
                theme TEXT DEFAULT 'dark',
                plugins_enabled TEXT,
                created_at DATETIME,
                last_active DATETIME
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                user_id TEXT,
                preference_key TEXT,
                preference_value TEXT,
                updated_at DATETIME,
                PRIMARY KEY (user_id, preference_key)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_user_profile(self, user_id: str, name: str, email: str, **kwargs) -> UserProfile:
        """Create a new user profile"""
        profile = UserProfile(
            user_id=user_id,
            name=name,
            email=email,
            preferences=kwargs.get('preferences', {}),
            language=kwargs.get('language', 'en'),
            voice_enabled=kwargs.get('voice_enabled', True),
            theme=kwargs.get('theme', 'dark'),
            plugins_enabled=kwargs.get('plugins_enabled', ["web_search", "weather", "code_interpreter"])
        )
        
        self._save_profile(profile)
        logger.info(f"Created user profile for {name} ({user_id})")
        return profile
    
    def _save_profile(self, profile: UserProfile):
        """Save profile to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_profiles 
            (user_id, name, email, preferences, language, voice_enabled, theme, plugins_enabled, created_at, last_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            profile.user_id,
            profile.name,
            profile.email,
            json.dumps(profile.preferences),
            profile.language,
            profile.voice_enabled,
            profile.theme,
            json.dumps(profile.plugins_enabled),
            profile.created_at.isoformat(),
            profile.last_active.isoformat()
        ))
        
        conn.commit()
        conn.close()
    
    def get_user_profile(self, user_id: str) -> Optional[UserProfile]:
        """Get user profile by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM user_profiles WHERE user_id = ?', (user_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return UserProfile(
                user_id=row[0],
                name=row[1],
                email=row[2],
                preferences=json.loads(row[3]),
                language=row[4],
                voice_enabled=bool(row[5]),
                theme=row[6],
                plugins_enabled=json.loads(row[7]),
                created_at=datetime.fromisoformat(row[8]),
                last_active=datetime.fromisoformat(row[9])
            )
        return None
    
    def update_preference(self, user_id: str, key: str, value: Any):
        """Update user preference"""
        profile = self.get_user_profile(user_id)
        if profile:
            profile.preferences[key] = value
            profile.last_active = datetime.now()
            self._save_profile(profile)
            logger.info(f"Updated preference {key} for user {user_id}")

class PluginManager:
    """Manages plugins for the chat system"""
    
    def __init__(self):
        self.plugins: Dict[str, Plugin] = {}
        self.loaded_plugins: Dict[str, Any] = {}
        self._initialize_plugins()
    
    def _initialize_plugins(self):
        """Initialize available plugins"""
        self.plugins = {
            "web_search": Plugin(
                name="Web Search",
                description="Search the web for real-time information",
                version="1.0.0",
                config={"search_engine": "google", "max_results": 5}
            ),
            "weather": Plugin(
                name="Weather",
                description="Get current weather information",
                version="1.0.0",
                config={"api_key": "", "units": "metric"}
            ),
            "code_interpreter": Plugin(
                name="Code Interpreter",
                description="Execute and analyze code",
                version="1.0.0",
                config={"allowed_languages": ["python", "javascript", "bash"]}
            ),
            "news": Plugin(
                name="News",
                description="Get latest news updates",
                version="1.0.0",
                config={"sources": ["bbc", "cnn", "reuters"]}
            ),
            "calculator": Plugin(
                name="Calculator",
                description="Perform mathematical calculations",
                version="1.0.0",
                config={"precision": 10}
            ),
            "translator": Plugin(
                name="Translator",
                description="Translate text between languages",
                version="1.0.0",
                config={"default_source": "auto", "default_target": "en"}
            )
        }
    
    def get_plugin(self, name: str) -> Optional[Plugin]:
        """Get plugin by name"""
        return self.plugins.get(name)
    
    def execute_plugin(self, plugin_name: str, user_input: str, user_id: str = None) -> Dict[str, Any]:
        """Execute a plugin with user input"""
        plugin = self.get_plugin(plugin_name)
        if not plugin or not plugin.enabled:
            return {"error": f"Plugin {plugin_name} not available or disabled"}
        
        try:
            if plugin_name == "web_search":
                return self._web_search(user_input)
            elif plugin_name == "weather":
                return self._get_weather(user_input)
            elif plugin_name == "code_interpreter":
                return self._interpret_code(user_input)
            elif plugin_name == "news":
                return self._get_news(user_input)
            elif plugin_name == "calculator":
                return self._calculate(user_input)
            elif plugin_name == "translator":
                return self._translate_text(user_input)
            else:
                return {"error": f"Plugin {plugin_name} not implemented"}
        except Exception as e:
            logger.error(f"Plugin {plugin_name} execution error: {e}")
            return {"error": f"Plugin execution failed: {str(e)}"}
    
    def _web_search(self, query: str) -> Dict[str, Any]:
        """Web search plugin"""
        try:
            # Simulate web search (in production, use actual search API)
            search_results = [
                {
                    "title": f"Search result for: {query}",
                    "url": f"https://example.com/search?q={query}",
                    "snippet": f"This is a simulated search result for '{query}'"
                }
            ]
            return {
                "type": "web_search",
                "query": query,
                "results": search_results,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"error": f"Web search failed: {str(e)}"}
    
    def _get_weather(self, location: str) -> Dict[str, Any]:
        """Weather plugin"""
        try:
            # Simulate weather data (in production, use actual weather API)
            weather_data = {
                "location": location,
                "temperature": "22°C",
                "condition": "Sunny",
                "humidity": "65%",
                "wind_speed": "10 km/h",
                "forecast": "Clear skies expected"
            }
            return {
                "type": "weather",
                "data": weather_data,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"error": f"Weather lookup failed: {str(e)}"}
    
    def _interpret_code(self, code: str) -> Dict[str, Any]:
        """Code interpreter plugin"""
        try:
            # Basic code analysis (in production, use proper code execution sandbox)
            language = "python"  # Default
            if "function" in code or "var" in code:
                language = "javascript"
            elif "#!/bin/bash" in code:
                language = "bash"
            
            # Simulate code execution
            result = {
                "language": language,
                "output": f"Code executed successfully in {language}",
                "analysis": "Code appears to be syntactically correct",
                "suggestions": ["Consider adding error handling", "Add comments for clarity"]
            }
            
            return {
                "type": "code_interpreter",
                "result": result,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"error": f"Code interpretation failed: {str(e)}"}
    
    def _get_news(self, topic: str = "general") -> Dict[str, Any]:
        """News plugin"""
        try:
            # Simulate news data (in production, use actual news API)
            news_items = [
                {
                    "title": f"Latest news about {topic}",
                    "summary": f"Breaking news and updates related to {topic}",
                    "source": "News API",
                    "published": datetime.now().isoformat()
                }
            ]
            return {
                "type": "news",
                "topic": topic,
                "items": news_items,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"error": f"News lookup failed: {str(e)}"}
    
    def _calculate(self, expression: str) -> Dict[str, Any]:
        """Calculator plugin"""
        try:
            # Safe evaluation of mathematical expressions
            allowed_chars = set("0123456789+-*/(). ")
            if not all(c in allowed_chars for c in expression):
                return {"error": "Invalid characters in expression"}
            
            result = eval(expression)
            return {
                "type": "calculator",
                "expression": expression,
                "result": result,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"error": f"Calculation failed: {str(e)}"}
    
    def _translate_text(self, text: str, source_lang: str = "auto", target_lang: str = "en") -> Dict[str, Any]:
        """Translator plugin"""
        try:
            # Simulate translation (in production, use actual translation API)
            translated_text = f"[Translated to {target_lang}]: {text}"
            return {
                "type": "translator",
                "original": text,
                "translated": translated_text,
                "source_language": source_lang,
                "target_language": target_lang,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"error": f"Translation failed: {str(e)}"}

class VoiceInterface:
    """Voice interface with TTS and STT capabilities"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.tts_engine = None
        self.whisper_model = None
        self._initialize_voice()
    
    def _initialize_voice(self):
        """Initialize voice components"""
        try:
            # Initialize Whisper for better STT
            self.whisper_model = whisper.load_model("base")
            logger.info("Voice interface initialized successfully")
        except Exception as e:
            logger.warning(f"Voice interface initialization failed: {e}")
    
    def speech_to_text(self, audio_file: str = None, use_microphone: bool = True) -> Dict[str, Any]:
        """Convert speech to text"""
        try:
            if use_microphone:
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source)
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            else:
                with sr.AudioFile(audio_file) as source:
                    audio = self.recognizer.record(source)
            
            # Try Whisper first, fallback to Google STT
            try:
                if self.whisper_model:
                    result = self.whisper_model.transcribe(audio_file if audio_file else "temp_audio.wav")
                    text = result["text"]
                else:
                    text = self.recognizer.recognize_google(audio)
            except:
                text = self.recognizer.recognize_google(audio)
            
            return {
                "success": True,
                "text": text,
                "confidence": 0.9,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def text_to_speech(self, text: str, language: str = "en", output_file: str = "output.mp3") -> Dict[str, Any]:
        """Convert text to speech"""
        try:
            tts = gTTS(text=text, lang=language, slow=False)
            tts.save(output_file)
            
            # Play audio (optional)
            try:
                pygame.mixer.init()
                pygame.mixer.music.load(output_file)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    pygame.time.Clock().tick(10)
            except:
                pass  # Audio playback not critical
            
            return {
                "success": True,
                "output_file": output_file,
                "duration": len(text) / 150,  # Rough estimate
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

class MultilingualManager:
    """Manages multilingual capabilities"""
    
    def __init__(self):
        self.supported_languages = {
            "en": "English",
            "es": "Spanish",
            "fr": "French",
            "de": "German",
            "it": "Italian",
            "pt": "Portuguese",
            "ru": "Russian",
            "zh": "Chinese",
            "ja": "Japanese",
            "ko": "Korean",
            "ar": "Arabic",
            "hi": "Hindi"
        }
        self.translators = {}
        self._initialize_translators()
    
    def _initialize_translators(self):
        """Initialize translation models"""
        try:
            # In production, use proper translation models
            logger.info("Multilingual manager initialized")
        except Exception as e:
            logger.warning(f"Translation initialization failed: {e}")
    
    def detect_language(self, text: str) -> Dict[str, Any]:
        """Detect the language of input text"""
        try:
            # Simple language detection (in production, use proper language detection)
            if any(char in text for char in "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"):
                detected_lang = "ru"
            elif any(char in text for char in "你好世界"):
                detected_lang = "zh"
            elif any(char in text for char in "こんにちは"):
                detected_lang = "ja"
            else:
                detected_lang = "en"  # Default
            
            return {
                "detected_language": detected_lang,
                "confidence": 0.8,
                "supported": detected_lang in self.supported_languages
            }
        except Exception as e:
            return {"error": f"Language detection failed: {str(e)}"}
    
    def translate_text(self, text: str, source_lang: str, target_lang: str) -> Dict[str, Any]:
        """Translate text between languages"""
        try:
            # Simulate translation (in production, use proper translation API)
            if source_lang == target_lang:
                translated_text = text
            else:
                translated_text = f"[{source_lang}→{target_lang}]: {text}"
            
            return {
                "original_text": text,
                "translated_text": translated_text,
                "source_language": source_lang,
                "target_language": target_lang,
                "confidence": 0.9
            }
        except Exception as e:
            return {"error": f"Translation failed: {str(e)}"}
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get list of supported languages"""
        return self.supported_languages

class CollaborativeMemory:
    """Real-time collaborative memory system"""
    
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.redis_client = redis.from_url(redis_url)
        self.memory_lock = threading.Lock()
        self.memory_queue = queue.Queue()
        self._start_memory_processor()
    
    def _start_memory_processor(self):
        """Start background memory processing"""
        def process_memory():
            while True:
                try:
                    memory_item = self.memory_queue.get(timeout=1)
                    self._store_memory(memory_item)
                except queue.Empty:
                    continue
                except Exception as e:
                    logger.error(f"Memory processing error: {e}")
        
        thread = threading.Thread(target=process_memory, daemon=True)
        thread.start()
    
    def add_memory(self, user_id: str, content: str, memory_type: str = "conversation", 
                   metadata: Dict[str, Any] = None) -> str:
        """Add memory item to collaborative memory"""
        memory_id = str(uuid.uuid4())
        memory_item = {
            "id": memory_id,
            "user_id": user_id,
            "content": content,
            "type": memory_type,
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat(),
            "access_count": 0
        }
        
        self.memory_queue.put(memory_item)
        return memory_id
    
    def _store_memory(self, memory_item: Dict[str, Any]):
        """Store memory item in Redis"""
        try:
            key = f"memory:{memory_item['id']}"
            self.redis_client.setex(key, 86400, json.dumps(memory_item))  # 24 hour expiry
            
            # Add to user's memory index
            user_key = f"user_memory:{memory_item['user_id']}"
            self.redis_client.lpush(user_key, memory_item['id'])
            self.redis_client.ltrim(user_key, 0, 999)  # Keep last 1000 memories
            
            # Add to global memory index
            global_key = f"global_memory:{memory_item['type']}"
            self.redis_client.lpush(global_key, memory_item['id'])
            self.redis_client.ltrim(global_key, 0, 999)
            
        except Exception as e:
            logger.error(f"Memory storage error: {e}")
    
    def retrieve_memory(self, user_id: str = None, memory_type: str = None, 
                       limit: int = 10) -> List[Dict[str, Any]]:
        """Retrieve memory items"""
        try:
            memories = []
            
            if user_id:
                # Get user-specific memories
                user_key = f"user_memory:{user_id}"
                memory_ids = self.redis_client.lrange(user_key, 0, limit - 1)
            elif memory_type:
                # Get type-specific memories
                global_key = f"global_memory:{memory_type}"
                memory_ids = self.redis_client.lrange(global_key, 0, limit - 1)
            else:
                # Get recent global memories
                memory_ids = self.redis_client.keys("memory:*")[:limit]
                memory_ids = [mid.decode().split(":")[1] for mid in memory_ids]
            
            for memory_id in memory_ids:
                if isinstance(memory_id, bytes):
                    memory_id = memory_id.decode()
                
                key = f"memory:{memory_id}"
                memory_data = self.redis_client.get(key)
                
                if memory_data:
                    memory = json.loads(memory_data)
                    memory["access_count"] += 1
                    self.redis_client.setex(key, 86400, json.dumps(memory))
                    memories.append(memory)
            
            return memories
        except Exception as e:
            logger.error(f"Memory retrieval error: {e}")
            return []
    
    def search_memory(self, query: str, user_id: str = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Search memory by content"""
        try:
            memories = self.retrieve_memory(user_id=user_id, limit=100)
            results = []
            
            for memory in memories:
                if query.lower() in memory["content"].lower():
                    results.append(memory)
                    if len(results) >= limit:
                        break
            
            return results
        except Exception as e:
            logger.error(f"Memory search error: {e}")
            return []
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get memory system statistics"""
        try:
            total_memories = len(self.redis_client.keys("memory:*"))
            total_users = len(self.redis_client.keys("user_memory:*"))
            total_types = len(self.redis_client.keys("global_memory:*"))
            
            return {
                "total_memories": total_memories,
                "total_users": total_users,
                "total_types": total_types,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"error": f"Stats retrieval failed: {str(e)}"}

class AdvancedFeaturesManager:
    """Main manager for all advanced features"""
    
    def __init__(self):
        self.user_manager = UserProfileManager()
        self.plugin_manager = PluginManager()
        self.voice_interface = VoiceInterface()
        self.multilingual_manager = MultilingualManager()
        self.collaborative_memory = CollaborativeMemory()
        
        logger.info("Advanced features manager initialized")
    
    def process_user_input(self, user_id: str, input_text: str, input_type: str = "text") -> Dict[str, Any]:
        """Process user input with all advanced features"""
        try:
            # Get user profile
            profile = self.user_manager.get_user_profile(user_id)
            if not profile:
                profile = self.user_manager.create_user_profile(
                    user_id, f"User_{user_id}", f"{user_id}@example.com"
                )
            
            # Update last active
            profile.last_active = datetime.now()
            self.user_manager._save_profile(profile)
            
            # Handle voice input
            if input_type == "voice":
                voice_result = self.voice_interface.speech_to_text()
                if voice_result["success"]:
                    input_text = voice_result["text"]
                else:
                    return {"error": "Voice recognition failed"}
            
            # Detect language
            lang_detection = self.multilingual_manager.detect_language(input_text)
            detected_lang = lang_detection.get("detected_language", "en")
            
            # Check for plugin commands
            plugin_result = self._check_plugin_commands(input_text, profile)
            
            # Store in collaborative memory
            memory_id = self.collaborative_memory.add_memory(
                user_id, input_text, "user_input", 
                {"language": detected_lang, "plugins_used": list(plugin_result.keys())}
            )
            
            # Prepare response
            response = {
                "user_id": user_id,
                "input_text": input_text,
                "detected_language": detected_lang,
                "plugins": plugin_result,
                "memory_id": memory_id,
                "user_preferences": profile.preferences,
                "timestamp": datetime.now().isoformat()
            }
            
            # Add voice response if enabled
            if profile.voice_enabled and input_type == "voice":
                voice_response = self.voice_interface.text_to_speech(
                    f"Processed: {input_text}", detected_lang
                )
                response["voice_response"] = voice_response
            
            return response
            
        except Exception as e:
            logger.error(f"Advanced features processing error: {e}")
            return {"error": f"Processing failed: {str(e)}"}
    
    def _check_plugin_commands(self, text: str, profile: UserProfile) -> Dict[str, Any]:
        """Check for plugin commands in text"""
        plugin_results = {}
        
        # Check for plugin keywords
        if any(word in text.lower() for word in ["search", "find", "look up"]):
            plugin_results["web_search"] = self.plugin_manager.execute_plugin("web_search", text)
        
        if any(word in text.lower() for word in ["weather", "temperature", "forecast"]):
            plugin_results["weather"] = self.plugin_manager.execute_plugin("weather", text)
        
        if any(word in text.lower() for word in ["code", "program", "execute"]):
            plugin_results["code_interpreter"] = self.plugin_manager.execute_plugin("code_interpreter", text)
        
        if any(word in text.lower() for word in ["news", "latest", "update"]):
            plugin_results["news"] = self.plugin_manager.execute_plugin("news", text)
        
        if any(word in text.lower() for word in ["calculate", "math", "compute"]):
            plugin_results["calculator"] = self.plugin_manager.execute_plugin("calculator", text)
        
        if any(word in text.lower() for word in ["translate", "language"]):
            plugin_results["translator"] = self.plugin_manager.execute_plugin("translator", text)
        
        return plugin_results
    
    def get_user_insights(self, user_id: str) -> Dict[str, Any]:
        """Get insights about user behavior"""
        try:
            profile = self.user_manager.get_user_profile(user_id)
            memories = self.collaborative_memory.retrieve_memory(user_id=user_id, limit=50)
            
            # Analyze user behavior
            total_interactions = len(memories)
            preferred_plugins = {}
            language_usage = {}
            
            for memory in memories:
                metadata = memory.get("metadata", {})
                
                # Count plugin usage
                plugins_used = metadata.get("plugins_used", [])
                for plugin in plugins_used:
                    preferred_plugins[plugin] = preferred_plugins.get(plugin, 0) + 1
                
                # Count language usage
                lang = metadata.get("language", "en")
                language_usage[lang] = language_usage.get(lang, 0) + 1
            
            return {
                "user_id": user_id,
                "total_interactions": total_interactions,
                "preferred_plugins": preferred_plugins,
                "language_usage": language_usage,
                "last_active": profile.last_active.isoformat() if profile else None,
                "voice_enabled": profile.voice_enabled if profile else False,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"error": f"Insights generation failed: {str(e)}"}

# Example usage
def main():
    """Example usage of advanced features"""
    manager = AdvancedFeaturesManager()
    
    # Test user input processing
    user_id = "test_user_123"
    result = manager.process_user_input(user_id, "What's the weather like today?")
    print("Processing result:", json.dumps(result, indent=2))
    
    # Test user insights
    insights = manager.get_user_insights(user_id)
    print("User insights:", json.dumps(insights, indent=2))
    
    # Test memory retrieval
    memories = manager.collaborative_memory.retrieve_memory(user_id=user_id)
    print(f"Retrieved {len(memories)} memories")

if __name__ == "__main__":
    main() 