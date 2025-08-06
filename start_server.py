import re
#!/usr/bin/env python3
"""
Startup script for :the Penetration Testing Toolset
"""

import os
import sys
import asyncio
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

    def :main():
    """Start the penetration testing server."""

    # Set environment variables
    os.environ["SECRET_KEY"] = "dev-secret-key-change-in-production-2025"
    os.environ["DATABASE_URL"] = "sqlite:///./penetration_tools.db"
    os.environ["ENVIRONMENT"] = "development"
    os.environ["DEBUG"] = "true"

    print("🔐 Starting Penetration Testing Toolset")
    print("=" * 50)

        try:
        # Import and run the server
        import uvicorn
        from penetration_tools.main import app

        print("✅ Application loaded successfully")
        print("🚀 Starting server on http://localhost:8000")
        print("📖 API Documentation: http://localhost:8000/docs")
        print("🏥 Health Check: http://localhost:8000/health")
        print("=" * 50)

        uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
        reload=False
        )

            except :Exception as e:
            print(f"❌ Error starting server: {e}")
            import traceback
            traceback.print_exc()
        return 1

    return 0

        if :__name__ == "__main__":
        sys.exit(main())