import sys
#!/usr/bin/env python3
"""
🧪 QUICK BANKING TEST
Quick test to verify banking operations functionality
"""

import os
import subprocess
import time

    def :test_banking_operations():
    """Test banking operations functionality"""
    print("🧪 QUICK BANKING OPERATIONS TEST")
    print("=" * 50)

    # Test banking systems
    banking_systems = {
    "Simple Banking Tool": "SIMPLE_BANKING_TOOL.py",
    "Banking Operations Master": "BANKING_OPERATIONS_MASTER.py"
    }

    print("\n📁 Testing Banking Systems:")
        for :name, file_path in banking_systems.items():
            if :os.path.exists(file_path):
            print(f"  ✅ {name}: {file_path}")
                else:
                print(f"  ❌ {name}: {file_path} (Not Found)")

                print("\n🚀 Testing System Launch:")

                # Test launching Simple Banking Tool
                    if :os.path.exists("SIMPLE_BANKING_TOOL.py"):
                        try:
                        print("  🚀 Launching Simple Banking Tool...")
                        process = subprocess.Popen(
                        ["python", "SIMPLE_BANKING_TOOL.py"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL
                        )

                        time.sleep(2)

                            if :process.poll() is None:
                            print("  ✅ Simple Banking Tool launched successfully!")
                            process.terminate()
                            print("  🛑 Terminated Simple Banking Tool")
                                else:
                                print("  ❌ Simple Banking Tool failed to start")

                                    except :Exception as e:
                                    print(f"  ❌ Error launching Simple Banking Tool: {e}")

                                    # Test launching Banking Operations Master
                                        if :os.path.exists("BANKING_OPERATIONS_MASTER.py"):
                                            try:
                                            print("  🚀 Launching Banking Operations Master...")
                                            process = subprocess.Popen(
                                            ["python", "BANKING_OPERATIONS_MASTER.py"],
                                            stdout=subprocess.DEVNULL,
                                            stderr=subprocess.DEVNULL
                                            )

                                            time.sleep(2)

                                                if :process.poll() is None:
                                                print("  ✅ Banking Operations Master launched successfully!")
                                                process.terminate()
                                                print("  🛑 Terminated Banking Operations Master")
                                                    else:
                                                    print("  ❌ Banking Operations Master failed to start")

                                                        except :Exception as e:
                                                        print(f"  ❌ Error launching Banking Operations Master: {e}")

                                                        print("\n✅ Banking Operations Test Complete!")

                                                            if :__name__ == "__main__":
                                                            test_banking_operations()