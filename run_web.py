#!/usr/bin/env python3
"""
Web Interface Startup Script
===========================

Simple script to run the human detection web interface.
This script handles environment setup and starts the Flask application.

Usage:
    python run_web.py

The web interface will be available at: http://localhost:5000
"""

import sys
import os
import subprocess

def check_dependencies():
    """Check if required dependencies are installed"""
    # Map package names to their import names
    package_imports = {
        'flask': 'flask',
        'opencv-python': 'cv2',
        'numpy': 'numpy', 
        'mediapipe': 'mediapipe',
        'pillow': 'PIL'
    }
    
    missing_packages = []
    
    for package, import_name in package_imports.items():
        try:
            __import__(import_name)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("Missing required packages:")
        for package in missing_packages:
            print(f"  - {package}")
        print("\nTo install missing packages, run:")
        print("  pip install -r requirements.txt")
        return False
    
    return True

def main():
    """Main startup function"""
    print("=" * 50)
    print("Human Detection Web Interface")
    print("=" * 50)
    
    # Check dependencies
    print("Checking dependencies...")
    if not check_dependencies():
        print("\nPlease install missing dependencies and try again.")
        sys.exit(1)
    
    print("All dependencies found!")
    print("\nStarting web interface...")
    print("The interface will be available at: http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        # Import and run the Flask app
        from app import app, detection_system
        
        # Cleanup function
        def cleanup():
            print("\nShutting down...")
            detection_system.stop_camera()
            print("Web interface stopped.")
        
        # Register cleanup function
        import atexit
        atexit.register(cleanup)
        
        # Start the Flask app
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
        
    except KeyboardInterrupt:
        print("\nShutdown requested by user")
        cleanup()
    except Exception as e:
        print(f"Error starting web interface: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
