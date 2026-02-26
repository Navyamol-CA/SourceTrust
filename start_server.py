#!/usr/bin/env python3
"""
Simple SourceTrust Server Startup
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("Starting SourceTrust server...")
    print("Loading ML models...")
    
    # Import and start app
    from app import app
    
    print("Models loaded successfully!")
    print("Starting Flask server on http://localhost:5000")
    print("Press Ctrl+C to stop")
    
    app.run(host='127.0.0.1', port=5000, debug=False)
    
except Exception as e:
    print(f"Error starting server: {e}")
    import traceback
    traceback.print_exc()
