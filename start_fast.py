#!/usr/bin/env python3
"""
Fast startup script for Findly - minimal services for testing
"""

import sys
import os

# Add current directory and ai_shopify_search to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.join(current_dir, 'ai_shopify_search'))

# Check for required dependencies
try:
    import uvicorn
except ImportError:
    print("❌ Error: uvicorn not found. Installing...")
    os.system("pip install uvicorn")
    import uvicorn

try:
    from PIL import Image
except ImportError:
    print("❌ Error: PIL (Pillow) not found. Installing...")
    os.system("pip install Pillow")
    from PIL import Image

try:
    from main import app
except ImportError as e:
    print(f"❌ Error importing main: {e}")
    print("🔧 Trying to fix imports...")
    
    # Try to import with explicit path
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("main", os.path.join(current_dir, "main.py"))
        main_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(main_module)
        app = main_module.app
        print("✅ Successfully imported main with explicit path")
    except Exception as e2:
        print(f"❌ Failed to import main: {e2}")
        print("💡 Please check that main.py exists and all dependencies are installed")
        sys.exit(1)

if __name__ == "__main__":
    print("🚀 Starting Findly (fast mode)...")
    print("📝 Minimal services loaded for testing")
    print("🌐 Server: http://localhost:8000")
    print("📚 Docs: http://localhost:8000/docs")
    print("⏹️  Press Ctrl+C to stop")
    
    try:
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            reload=False,  # Disable reload for faster startup
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1) 