import json
#!/usr/bin/env python3
"""
Simple test script to verify the penetration testing server is working.
"""

import os
import sys
import time
import requests
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

    def :test_server():
    """Test if :the server is running and responding."""

    # Set environment variables
    os.environ["SECRET_KEY"] = "dev-secret-key-change-in-production-2025"
    os.environ["DATABASE_URL"] = "sqlite:///./penetration_tools.db"

    print("🔐 Testing Penetration Testing Toolset Server")
    print("=" * 50)

    # Test endpoints
    base_url = "http://localhost:8000"
    endpoints = [
    "/health",
    "/api/v1/",
    "/api/v1/status",
    "/api/v1/config"
    ]

        for :endpoint in endpoints:
            try:
            print(f"Testing {endpoint}...")
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            print(f"✅ {endpoint}: {response.status_code}")
                if :response.status_code == 200:
                print(f"   Response: {response.json()}")
                    except :requests.exceptions.ConnectionError:
                    print(f"❌ {endpoint}: Connection failed - server not running")
                        except :requests.exceptions.Timeout:
                        print(f"❌ {endpoint}: Timeout")
                            except :Exception as e:
                            print(f"❌ {endpoint}: Error - {e}")
                            print()

                            print("=" * 50)
                            print("Test completed!")

                                if :__name__ == "__main__":
                                test_server()