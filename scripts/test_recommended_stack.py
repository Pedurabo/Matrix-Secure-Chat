#!/usr/bin/env python3
"""
Test Recommended Stack for Secure Chat AI
Demonstrates LLaMA 3, Mistral, Mixtral, GPT-J with Hugging Face + DeepSpeed + LoRA
"""

import sys
import json
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

def test_recommended_stack():
    """Test the recommended stack implementation"""
    print("🚀 Testing Recommended Stack for Secure Chat AI")
    print("=" * 60)
    
    try:
        # Import the recommended stack
        from src.ai.recommended_stack import RecommendedModelStack
        
        # Configuration
        config = {
            'model_type': 'mistral',  # or 'llama3', 'mixtral', 'gptj'
            'vector_store': {
                'type': 'faiss',
                'dimension': 768
            },
            'moderation': {
                'type': 'custom'
            }
        }
        
        print(f"📋 Configuration: {json.dumps(config, indent=2)}")
        
        # Initialize model stack
        print("\n🔧 Initializing Model Stack...")
        start_time = time.time()
        
        model_stack = RecommendedModelStack(config)
        
        init_time = time.time() - start_time
        print(f"✅ Model Stack initialized in {init_time:.2f} seconds")
        print(f"🎯 Current Model: {model_stack.current_model}")
        
        # Test message generation
        print("\n💬 Testing Message Generation...")
        
        test_prompts = [
            "Hello, how are you today?",
            "What is artificial intelligence?",
            "Write a simple Python function to calculate fibonacci numbers",
            "Explain the benefits of using open-source AI models"
        ]
        
        for i, prompt in enumerate(test_prompts, 1):
            print(f"\n📝 Test {i}: {prompt}")
            
            start_time = time.time()
            result = model_stack.generate_response(
                prompt=prompt,
                user_id="test_user",
                max_new_tokens=100,
                temperature=0.7
            )
            generation_time = time.time() - start_time
            
            if result['success']:
                print(f"✅ Response generated in {generation_time:.2f}s")
                print(f"🤖 Model: {result['model']}")
                print(f"📄 Response: {result['response'][:200]}...")
                
                if result.get('moderation'):
                    mod = result['moderation']
                    print(f"🛡️ Moderation: Safe={mod['safe']}, Flags={mod.get('flags', [])}")
            else:
                print(f"❌ Generation failed: {result['error']}")
        
        # Test memory search
        print("\n🧠 Testing Memory Search...")
        
        search_query = "artificial intelligence"
        search_results = model_stack.search_memory(
            query=search_query,
            user_id="test_user",
            limit=3
        )
        
        print(f"🔍 Search query: '{search_query}'")
        print(f"📊 Found {len(search_results)} results")
        
        for i, result in enumerate(search_results, 1):
            print(f"  {i}. Score: {result['score']:.3f}")
            print(f"     Prompt: {result['prompt'][:100]}...")
            print(f"     Response: {result['response'][:100]}...")
        
        # Test model info
        print("\n📊 Model Information...")
        print(f"Current Model: {model_stack.current_model}")
        print(f"Available Models: {list(model_stack.models.keys())}")
        print(f"Vector Store: {type(model_stack.vector_store).__name__}")
        print(f"Moderation: {type(model_stack.moderation_pipeline).__name__}")
        
        print("\n✅ Recommended Stack Test Complete!")
        print("=" * 60)
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("💡 Make sure all dependencies are installed:")
        print("   pip install -r requirements/recommended_stack.txt")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

def test_api_endpoints():
    """Test FastAPI endpoints"""
    print("\n🌐 Testing API Endpoints...")
    
    import requests
    import time
    
    base_url = "http://localhost:8000"
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health endpoint: OK")
            print(f"   Status: {response.json()}")
        else:
            print(f"❌ Health endpoint: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Health endpoint: {e}")
    
    # Test models endpoint
    try:
        response = requests.get(f"{base_url}/models", timeout=5)
        if response.status_code == 200:
            print("✅ Models endpoint: OK")
            print(f"   Models: {response.json()}")
        else:
            print(f"❌ Models endpoint: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Models endpoint: {e}")
    
    # Test chat endpoint
    try:
        chat_data = {
            "prompt": "Hello, this is a test message",
            "user_id": "test_user",
            "max_new_tokens": 50,
            "temperature": 0.7
        }
        
        response = requests.post(
            f"{base_url}/chat",
            json=chat_data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Chat endpoint: OK")
            print(f"   Success: {result.get('success')}")
            if result.get('success'):
                print(f"   Response: {result.get('response', '')[:100]}...")
                print(f"   Model: {result.get('model')}")
        else:
            print(f"❌ Chat endpoint: {response.status_code}")
            print(f"   Error: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Chat endpoint: {e}")

def test_frontend():
    """Test frontend availability"""
    print("\n🎨 Testing Frontend...")
    
    import requests
    
    try:
        response = requests.get("http://localhost:3000", timeout=5)
        if response.status_code == 200:
            print("✅ Frontend: Available at http://localhost:3000")
        else:
            print(f"❌ Frontend: Status {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Frontend: {e}")
        print("💡 Start the frontend with: cd frontend/nextjs-recommended-stack && npm run dev")

def main():
    """Main test function"""
    print("🔐 Secure Chat AI - Recommended Stack Test Suite")
    print("=" * 60)
    
    # Test model stack
    test_recommended_stack()
    
    # Test API endpoints
    test_api_endpoints()
    
    # Test frontend
    test_frontend()
    
    print("\n🎉 All tests completed!")
    print("\n📋 Next Steps:")
    print("1. Start the backend: python src/ai/recommended_stack.py")
    print("2. Start the frontend: cd frontend/nextjs-recommended-stack && npm run dev")
    print("3. Or use Docker: docker-compose -f docker-compose.recommended-stack.yml up")
    print("4. Access the application at http://localhost:3000")

if __name__ == "__main__":
    main() 