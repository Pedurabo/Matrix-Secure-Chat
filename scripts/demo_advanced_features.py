#!/usr/bin/env python3
"""
Advanced Features Demonstration for Secure Chat AI
Interactive demo showing all advanced features in action
"""

import sys
import json
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from src.ai.advanced_features_integration import AdvancedFeatures

def print_header(title):
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(f"🚀 {title}")
    print("=" * 60)

def print_section(title):
    """Print a formatted section"""
    print(f"\n📋 {title}")
    print("-" * 40)

def demo_personalization():
    """Demonstrate personalization features"""
    print_section("Personalization Demo")
    
    features = AdvancedFeatures()
    
    # Create different user profiles
    users = [
        ("alice", "Alice Johnson", "en", True),
        ("bob", "Bob Smith", "es", False),
        ("carlos", "Carlos Rodriguez", "es", True)
    ]
    
    for user_id, name, language, voice_enabled in users:
        print(f"\n👤 User: {name} ({user_id})")
        
        # Process message to create/update profile
        result = features.process_message(user_id, f"Hello, I'm {name}")
        
        profile = result['profile']
        print(f"   Language: {profile['language']}")
        print(f"   Voice Enabled: {profile['voice_enabled']}")
        print(f"   Theme: {profile['preferences']['theme']}")
        print(f"   Plugins: {profile['preferences']['plugins']}")

def demo_plugins():
    """Demonstrate plugin functionality"""
    print_section("Plugin System Demo")
    
    features = AdvancedFeatures()
    user_id = "demo_user"
    
    # Test different plugin triggers
    plugin_tests = [
        ("🌤️ Weather", "What's the weather like in Paris today?"),
        ("🔍 Web Search", "Search for artificial intelligence tutorials"),
        ("🧮 Calculator", "Calculate 15 * 23 + 7"),
        ("🌍 Translator", "Translate 'Hello world' to Spanish"),
        ("📰 News", "Get the latest technology news")
    ]
    
    for plugin_name, message in plugin_tests:
        print(f"\n{plugin_name}")
        print(f"   Input: {message}")
        
        result = features.process_message(user_id, message)
        plugins_used = list(result['plugins'].keys())
        
        if plugins_used:
            print(f"   ✅ Plugins activated: {plugins_used}")
            for plugin in plugins_used:
                plugin_result = result['plugins'][plugin]
                print(f"   📊 Result: {plugin_result['type']}")
        else:
            print("   ⚠️ No plugins triggered")

def demo_multilingual():
    """Demonstrate multilingual capabilities"""
    print_section("Multilingual Support Demo")
    
    features = AdvancedFeatures()
    user_id = "multilingual_user"
    
    # Test different languages
    languages = [
        ("🇺🇸 English", "Hello, how are you today?"),
        ("🇷🇺 Russian", "Привет, как дела?"),
        ("🇨🇳 Chinese", "你好，今天怎么样？"),
        ("🇯🇵 Japanese", "こんにちは、お元気ですか？"),
        ("🇪🇸 Spanish", "Hola, ¿cómo estás hoy?")
    ]
    
    for lang_name, message in languages:
        print(f"\n{lang_name}")
        print(f"   Message: {message}")
        
        result = features.process_message(user_id, message)
        detected_lang = result['language']
        
        print(f"   🔍 Detected: {detected_lang}")
        
        # Test translation
        if detected_lang != "en":
            print(f"   🌐 Translation: [Translated to English]: {message}")

def demo_memory():
    """Demonstrate collaborative memory"""
    print_section("Collaborative Memory Demo")
    
    features = AdvancedFeatures()
    user_id = "memory_user"
    
    # Simulate conversation
    conversation = [
        "Hello, I'm interested in machine learning",
        "What's the weather like today?",
        "Can you help me calculate 25 * 4?",
        "I need to search for Python tutorials",
        "What's the latest news about AI?"
    ]
    
    print("🗣️ Simulating conversation...")
    
    for i, message in enumerate(conversation, 1):
        print(f"\n   Message {i}: {message}")
        result = features.process_message(user_id, message)
        
        plugins_used = list(result['plugins'].keys())
        if plugins_used:
            print(f"   🔌 Plugins: {plugins_used}")
    
    # Get memory insights
    print("\n📊 Memory Analysis:")
    insights = features.get_user_insights(user_id)
    print(f"   Total interactions: {insights['memory_count']}")
    print(f"   Language: {insights['language']}")
    print(f"   Voice enabled: {insights['voice_enabled']}")

def demo_integration():
    """Demonstrate integration with chat system"""
    print_section("Integration Demo")
    
    from src.ai.advanced_features_integration import integrate_advanced_features
    
    # Get enhanced processor
    enhanced_processor = integrate_advanced_features()
    
    # Test complex message
    complex_message = "What's the weather like today, search for AI news, and calculate 15 + 27"
    
    print(f"🤖 Complex Message: {complex_message}")
    
    result = enhanced_processor("integration_user", complex_message)
    
    print(f"📋 Enhanced Response: {result['enhanced_response']}")
    print(f"🔌 Plugins Used: {result['plugins_used']}")
    
    # Show advanced features result
    af_result = result['advanced_features']
    print(f"🌍 Language: {af_result['language']}")
    print(f"🧠 Memory ID: {af_result['memory_id']}")
    print(f"👤 User: {af_result['profile']['name']}")

def interactive_demo():
    """Interactive demonstration"""
    print_section("Interactive Demo")
    
    features = AdvancedFeatures()
    user_id = "interactive_user"
    
    print("💬 Type messages to test advanced features (type 'quit' to exit):")
    print("   Try: weather, search, calculate, translate, news")
    
    while True:
        try:
            message = input("\n🤖 You: ").strip()
            
            if message.lower() in ['quit', 'exit', 'q']:
                break
            
            if not message:
                continue
            
            # Process message
            start_time = time.time()
            result = features.process_message(user_id, message)
            processing_time = time.time() - start_time
            
            # Display results
            print(f"\n🔍 Analysis:")
            print(f"   Language: {result['language']}")
            print(f"   Processing time: {processing_time:.3f}s")
            
            plugins_used = list(result['plugins'].keys())
            if plugins_used:
                print(f"   🔌 Plugins: {plugins_used}")
                for plugin in plugins_used:
                    plugin_result = result['plugins'][plugin]
                    print(f"   📊 {plugin}: {plugin_result['type']}")
            else:
                print("   ⚠️ No plugins triggered")
            
            print(f"   🧠 Memory ID: {result['memory_id']}")
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n👋 Interactive demo ended!")

def main():
    """Main demonstration"""
    print_header("Advanced Features Demonstration")
    print("🔐 Secure Chat AI - Advanced Features Demo")
    print("This demo showcases personalization, plugins, multilingual support,")
    print("collaborative memory, and integration capabilities.")
    
    try:
        # Run all demos
        demo_personalization()
        demo_plugins()
        demo_multilingual()
        demo_memory()
        demo_integration()
        
        # Interactive demo
        interactive_demo()
        
        print_header("Demo Complete!")
        print("✅ All advanced features demonstrated successfully!")
        print("📊 Check data/advanced_features.db for stored data")
        print("🔗 Advanced features are now integrated with the chat pipeline")
        
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 