#!/usr/bin/env python3
"""
Launch Script for Secure Chat AI
Starts the backend and serves the frontend
"""

import subprocess
import sys
import time
import webbrowser
import threading
from pathlib import Path

def start_backend():
    """Start the backend server"""
    print("🚀 Starting Secure Chat AI Backend...")
    try:
        # Start the recommended stack backend
        subprocess.run([
            sys.executable, "src/ai/recommended_stack.py"
        ], check=True)
    except KeyboardInterrupt:
        print("\n⚠️ Backend stopped by user")
    except Exception as e:
        print(f"❌ Backend error: {e}")

def start_frontend():
    """Start the frontend server"""
    print("🎨 Starting Secure Chat AI Frontend...")
    try:
        # Start a simple HTTP server
        subprocess.run([
            sys.executable, "-m", "http.server", "3000"
        ], check=True)
    except KeyboardInterrupt:
        print("\n⚠️ Frontend stopped by user")
    except Exception as e:
        print(f"❌ Frontend error: {e}")

def open_browser():
    """Open browser after a delay"""
    time.sleep(3)
    print("🌐 Opening browser...")
    webbrowser.open("http://localhost:3000")

def main():
    """Main launch function"""
    print("🔐 Secure Chat AI - Launching Application")
    print("=" * 50)
    
    # Create threads for backend and frontend
    backend_thread = threading.Thread(target=start_backend, daemon=True)
    frontend_thread = threading.Thread(target=start_frontend, daemon=True)
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    
    try:
        # Start backend
        print("📡 Starting backend on port 8000...")
        backend_thread.start()
        
        # Wait a bit for backend to start
        time.sleep(2)
        
        # Start frontend
        print("🎨 Starting frontend on port 3000...")
        frontend_thread.start()
        
        # Open browser
        browser_thread.start()
        
        print("\n✅ Application launched successfully!")
        print("📋 Access Points:")
        print("   Frontend: http://localhost:3000")
        print("   Backend API: http://localhost:8000")
        print("   API Docs: http://localhost:8000/docs")
        print("\n🔄 Press Ctrl+C to stop the application")
        
        # Keep main thread alive
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n👋 Shutting down Secure Chat AI...")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Launch error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 