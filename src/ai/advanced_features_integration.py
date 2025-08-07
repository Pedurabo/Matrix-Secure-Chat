#!/usr/bin/env python3
"""
Advanced Features Integration for Secure Chat AI
Simple integration with existing pipeline
"""

import json
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
from loguru import logger

class AdvancedFeatures:
    """Simple advanced features for secure chat"""
    
    def __init__(self):
        self.db_path = "data/advanced_features.db"
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
        
        # Available plugins
        self.plugins = {
            "web_search": self._web_search,
            "weather": self._weather,
            "calculator": self._calculator,
            "translator": self._translator,
            "news": self._news
        }
        
        # Supported languages
        self.languages = ["en", "es", "fr", "de", "zh", "ja", "ru"]
        
        logger.info("Advanced features initialized")
    
    def _init_database(self):
        """Initialize database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profiles (
                user_id TEXT PRIMARY KEY,
                name TEXT,
                preferences TEXT,
                language TEXT DEFAULT 'en',
                voice_enabled BOOLEAN DEFAULT 1,
                created_at DATETIME
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS memory (
                id TEXT PRIMARY KEY,
                user_id TEXT,
                content TEXT,
                timestamp DATETIME
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def process_message(self, user_id: str, message: str) -> Dict[str, Any]:
        """Process message with advanced features"""
        try:
            # Get or create user profile
            profile = self._get_user_profile(user_id)
            
            # Detect language
            language = self._detect_language(message)
            
            # Check for plugins
            plugin_results = self._check_plugins(message)
            
            # Store in memory
            memory_id = self._store_memory(user_id, message)
            
            # Update user activity
            self._update_user_activity(user_id)
            
            return {
                "user_id": user_id,
                "message": message,
                "language": language,
                "plugins": plugin_results,
                "memory_id": memory_id,
                "profile": profile,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Advanced features error: {e}")
            return {"error": str(e)}
    
    def _get_user_profile(self, user_id: str) -> Dict[str, Any]:
        """Get or create user profile"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM user_profiles WHERE user_id = ?', (user_id,))
        row = cursor.fetchone()
        
        if row:
            profile = {
                "user_id": row[0],
                "name": row[1],
                "preferences": json.loads(row[2]),
                "language": row[3],
                "voice_enabled": bool(row[4]),
                "created_at": row[5]
            }
        else:
            # Create new profile
            profile = {
                "user_id": user_id,
                "name": f"User_{user_id}",
                "preferences": {"theme": "dark", "plugins": ["web_search", "weather"]},
                "language": "en",
                "voice_enabled": True,
                "created_at": datetime.now().isoformat()
            }
            
            cursor.execute('''
                INSERT INTO user_profiles (user_id, name, preferences, language, voice_enabled, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                profile["user_id"],
                profile["name"],
                json.dumps(profile["preferences"]),
                profile["language"],
                profile["voice_enabled"],
                profile["created_at"]
            ))
        
        conn.commit()
        conn.close()
        return profile
    
    def _detect_language(self, text: str) -> str:
        """Simple language detection"""
        if any(char in text for char in "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"):
            return "ru"
        elif any(char in text for char in "你好世界"):
            return "zh"
        elif any(char in text for char in "こんにちは"):
            return "ja"
        else:
            return "en"
    
    def _check_plugins(self, message: str) -> Dict[str, Any]:
        """Check for plugin commands"""
        results = {}
        message_lower = message.lower()
        
        if any(word in message_lower for word in ["search", "find", "look up"]):
            results["web_search"] = self._web_search(message)
        
        if any(word in message_lower for word in ["weather", "temperature", "forecast"]):
            results["weather"] = self._weather(message)
        
        if any(word in message_lower for word in ["calculate", "math", "compute"]):
            results["calculator"] = self._calculator(message)
        
        if any(word in message_lower for word in ["translate", "language"]):
            results["translator"] = self._translator(message)
        
        if any(word in message_lower for word in ["news", "latest", "update"]):
            results["news"] = self._news(message)
        
        return results
    
    def _web_search(self, query: str) -> Dict[str, Any]:
        """Web search plugin"""
        return {
            "type": "web_search",
            "query": query,
            "results": [{"title": f"Search result for: {query}", "url": "https://example.com"}],
            "timestamp": datetime.now().isoformat()
        }
    
    def _weather(self, location: str) -> Dict[str, Any]:
        """Weather plugin"""
        return {
            "type": "weather",
            "location": location,
            "data": {
                "temperature": "22°C",
                "condition": "Sunny",
                "humidity": "65%"
            },
            "timestamp": datetime.now().isoformat()
        }
    
    def _calculator(self, expression: str) -> Dict[str, Any]:
        """Calculator plugin"""
        try:
            # Extract numbers and basic operations
            import re
            numbers = re.findall(r'\d+', expression)
            if len(numbers) >= 2:
                result = int(numbers[0]) + int(numbers[1])  # Simple addition
            else:
                result = "Invalid expression"
            
            return {
                "type": "calculator",
                "expression": expression,
                "result": result,
                "timestamp": datetime.now().isoformat()
            }
        except:
            return {
                "type": "calculator",
                "expression": expression,
                "result": "Calculation failed",
                "timestamp": datetime.now().isoformat()
            }
    
    def _translator(self, text: str) -> Dict[str, Any]:
        """Translator plugin"""
        return {
            "type": "translator",
            "original": text,
            "translated": f"[Translated]: {text}",
            "timestamp": datetime.now().isoformat()
        }
    
    def _news(self, topic: str) -> Dict[str, Any]:
        """News plugin"""
        return {
            "type": "news",
            "topic": topic,
            "items": [{"title": f"Latest news about {topic}", "summary": "Breaking news"}],
            "timestamp": datetime.now().isoformat()
        }
    
    def _store_memory(self, user_id: str, content: str) -> str:
        """Store message in memory"""
        memory_id = str(uuid.uuid4())
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO memory (id, user_id, content, timestamp)
            VALUES (?, ?, ?, ?)
        ''', (memory_id, user_id, content, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        
        return memory_id
    
    def _update_user_activity(self, user_id: str):
        """Update user activity timestamp"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE user_profiles 
            SET created_at = ? 
            WHERE user_id = ?
        ''', (datetime.now().isoformat(), user_id))
        
        conn.commit()
        conn.close()
    
    def get_user_insights(self, user_id: str) -> Dict[str, Any]:
        """Get user insights"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get user profile
            cursor.execute('SELECT * FROM user_profiles WHERE user_id = ?', (user_id,))
            profile_row = cursor.fetchone()
            
            # Get memory count
            cursor.execute('SELECT COUNT(*) FROM memory WHERE user_id = ?', (user_id,))
            memory_count = cursor.fetchone()[0]
            
            conn.close()
            
            if profile_row:
                return {
                    "user_id": user_id,
                    "name": profile_row[1],
                    "language": profile_row[3],
                    "voice_enabled": bool(profile_row[4]),
                    "memory_count": memory_count,
                    "last_active": profile_row[5],
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {"error": "User not found"}
                
        except Exception as e:
            return {"error": str(e)}

# Integration function for existing chat system
def integrate_advanced_features():
    """Integrate advanced features with existing chat system"""
    features = AdvancedFeatures()
    
    def enhanced_chat_processor(user_id: str, message: str) -> Dict[str, Any]:
        """Enhanced chat processor with advanced features"""
        # Process with advanced features
        advanced_result = features.process_message(user_id, message)
        
        # Return enhanced response
        return {
            "original_message": message,
            "advanced_features": advanced_result,
            "enhanced_response": f"Enhanced response for: {message}",
            "plugins_used": list(advanced_result.get("plugins", {}).keys()),
            "timestamp": datetime.now().isoformat()
        }
    
    return enhanced_chat_processor

# Example usage
if __name__ == "__main__":
    # Test advanced features
    features = AdvancedFeatures()
    
    # Test message processing
    result = features.process_message("test_user", "What's the weather like today?")
    print("Advanced features result:", json.dumps(result, indent=2))
    
    # Test user insights
    insights = features.get_user_insights("test_user")
    print("User insights:", json.dumps(insights, indent=2)) 