#!/usr/bin/env python3
"""
Test Advanced Features for Secure Chat AI
Demonstrates personalization, plugins, voice interface, multilingual, and collaborative memory
"""

import sys
import json
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from src.ai.advanced_features_integration import AdvancedFeatures

def test_advanced_features():
    """Test all advanced features"""
    print("🚀 Testing Advanced Features for Secure Chat AI")
    print("=" * 60)
    
    # Initialize advanced features
    features = AdvancedFeatures()
    
    # Test 1: Personalization
    print("\n📊 Test 1: Personalization")
    print("-" * 30)
    
    user_id = "test_user_123"
    result = features.process_message(user_id, "Hello, this is my first message")
    print(f"User Profile: {json.dumps(result['profile'], indent=2)}")
    
    # Test 2: Plugin Detection
    print("\n🔌 Test 2: Plugin Detection")
    print("-" * 30)
    
    test_messages = [
        "What's the weather like today?",
        "Search for machine learning tutorials",
        "Calculate 15 + 27",
        "Translate 'Hello world' to Spanish",
        "Get the latest news about AI"
    ]
    
    for message in test_messages:
        result = features.process_message(user_id, message)
        plugins_used = list(result['plugins'].keys())
        print(f"Message: '{message}'")
        print(f"Plugins: {plugins_used}")
        print(f"Language: {result['language']}")
        print()
    
    # Test 3: Multilingual Support
    print("\n🌍 Test 3: Multilingual Support")
    print("-" * 30)
    
    multilingual_messages = [
        "Hello world",  # English
        "Привет мир",   # Russian
        "你好世界",      # Chinese
        "こんにちは世界"  # Japanese
    ]
    
    for message in multilingual_messages:
        result = features.process_message(user_id, message)
        print(f"Message: '{message}' -> Language: {result['language']}")
    
    # Test 4: User Insights
    print("\n📈 Test 4: User Insights")
    print("-" * 30)
    
    insights = features.get_user_insights(user_id)
    print(f"User Insights: {json.dumps(insights, indent=2)}")
    
    # Test 5: Memory System
    print("\n🧠 Test 5: Memory System")
    print("-" * 30)
    
    # Add more messages to build memory
    for i in range(5):
        features.process_message(user_id, f"Memory test message {i+1}")
    
    insights = features.get_user_insights(user_id)
    print(f"Total interactions: {insights['memory_count']}")
    
    print("\n✅ Advanced Features Test Complete!")
    print("=" * 60)

def test_plugin_functions():
    """Test individual plugin functions"""
    print("\n🔧 Testing Individual Plugins")
    print("=" * 40)
    
    features = AdvancedFeatures()
    
    # Test each plugin
    plugins = {
        "web_search": "Search for Python tutorials",
        "weather": "Weather in New York",
        "calculator": "Calculate 25 * 4",
        "translator": "Translate 'Hello world'",
        "news": "Latest technology news"
    }
    
    for plugin_name, test_input in plugins.items():
        print(f"\n{plugin_name.upper()} Plugin:")
        result = features.plugins[plugin_name](test_input)
        print(f"Input: {test_input}")
        print(f"Result: {json.dumps(result, indent=2)}")

def test_integration():
    """Test integration with existing chat system"""
    print("\n🔗 Testing Integration")
    print("=" * 30)
    
    # Import integration function
    from src.ai.advanced_features_integration import integrate_advanced_features
    
    # Get enhanced chat processor
    enhanced_processor = integrate_advanced_features()
    
    # Test enhanced processing
    user_id = "integration_test_user"
    test_message = "What's the weather like and search for AI news?"
    
    result = enhanced_processor(user_id, test_message)
    print(f"Enhanced Processing Result:")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    try:
        # Run all tests
        test_advanced_features()
        test_plugin_functions()
        test_integration()
        
        print("\n🎉 All Advanced Features Tests Passed!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc() 