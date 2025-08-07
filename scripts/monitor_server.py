#!/usr/bin/env python3
"""
Server Monitoring and Diagnostics Script
"""

import requests
import subprocess
import sys
import os
from pathlib import Path

def check_server_status():
    """Check if server is running and what it's serving"""
    print("🔍 **SERVER MONITORING DIAGNOSTICS**")
    print("=" * 50)
    
    # Check if port 3000 is listening
    try:
        result = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
        if ':3000' in result.stdout:
            print("✅ Port 3000 is listening")
        else:
            print("❌ Port 3000 is not listening")
            return False
    except Exception as e:
        print(f"❌ Error checking netstat: {e}")
        return False
    
    # Test root endpoint
    try:
        response = requests.get('http://localhost:3000/', timeout=5)
        print(f"✅ Root endpoint status: {response.status_code}")
        if response.status_code == 200:
            content = response.text[:200] + "..." if len(response.text) > 200 else response.text
            print(f"📄 Content preview: {content}")
    except Exception as e:
        print(f"❌ Error testing root endpoint: {e}")
        return False
    
    # Test specific files
    files_to_test = [
        'status-dashboard.html',
        'index.html', 
        'secure_chat_client.html'
    ]
    
    for file in files_to_test:
        try:
            response = requests.get(f'http://localhost:3000/{file}', timeout=5)
            print(f"✅ {file}: {response.status_code}")
        except Exception as e:
            print(f"❌ {file}: {e}")
    
    return True

def check_file_structure():
    """Check the file structure in public directory"""
    print("\n📁 **FILE STRUCTURE CHECK**")
    print("=" * 50)
    
    public_dir = Path("public")
    if not public_dir.exists():
        print("❌ Public directory does not exist")
        return False
    
    print(f"✅ Public directory exists: {public_dir.absolute()}")
    
    files = list(public_dir.glob("*.html"))
    for file in files:
        print(f"📄 {file.name} ({file.stat().st_size} bytes)")
    
    return len(files) > 0

def main():
    """Main monitoring function"""
    print("🚀 **SECURE CHAT AI - SERVER MONITORING**")
    print("=" * 60)
    
    # Check file structure
    if not check_file_structure():
        print("❌ File structure issues detected")
        return
    
    # Check server status
    if not check_server_status():
        print("❌ Server issues detected")
        return
    
    print("\n✅ **MONITORING COMPLETE**")
    print("=" * 60)

if __name__ == "__main__":
    main() 