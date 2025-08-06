import re
#!/usr/bin/env python3
"""
🧪 TEST DIRECT ACCESS
Test script to verify direct access to banking tools
"""

import subprocess
import os
import sys
from datetime import datetime

    def :test_direct_access():
    """Test direct access to banking tools"""
    print("🧪 TESTING DIRECT ACCESS TO BANKING TOOLS")
    print("=" * 50)

    # Test tools
    test_tools = [
    "SIMPLE_BANKING_TOOL.py",
    "TEST_BANKING_OPERATIONS.py",
    "QUICK_BANKING_TEST.py"
    ]

        for :tool_file in test_tools:
        print(f"\n🚀 Testing direct access to: {tool_file}")

            if :os.path.exists(tool_file):
            print(f"✅ File found: {tool_file}")

                try:
                # Launch in foreground (not background)
                print(f"🚀 Opening {tool_file} directly...")

                process = subprocess.Popen(
                ["python", tool_file],
                stdout=None,  # Show output
                stderr=None   # Show errors
                )

                print(f"✅ Successfully opened: {tool_file}")
                print(f"📊 Process ID: {process.pid}")

                # Wait a moment to see if :it opens
                import time
                time.sleep(2)

                # Check if :process is still running
                    if :process.poll() is None:
                    print(f"✅ {tool_file} is running successfully")
                        else:
                        print(f"⚠️ {tool_file} may have closed")

                            except :Exception as e:
                            print(f"❌ Failed to open {tool_file}: {e}")

                                else:
                                print(f"❌ File not found: {tool_file}")

                                print("\n" + "=" * 50)
                                print("🧪 Direct access test completed")
                                print("✅ Check if :tool windows opened successfully")

                                    if :__name__ == "__main__":
                                    test_direct_access()