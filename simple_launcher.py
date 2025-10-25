#!/usr/bin/env python3
"""
Simple launcher for Background Removal App
This version is more reliable for PyInstaller
"""

import sys
import os
import webbrowser
import threading
import time

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def open_browser_delayed():
    """Open browser after delay"""
    time.sleep(3)
    try:
        webbrowser.open('http://localhost:5000')
        print("Web interface opened in browser!")
    except Exception as e:
        print(f"Could not open browser automatically: {e}")
        print("Please manually open: http://localhost:5000")

def main():
    """Main function"""
    print("=" * 60)
    print("Background Removal App")
    print("=" * 60)
    print("Starting web interface...")
    print("The app will open in your browser automatically.")
    print("If not, go to: http://localhost:5000")
    print("Press Ctrl+C to stop the application.")
    print("=" * 60)
    
    try:
        # Import and start the Flask app
        from app import app, detection_system
        
        # Start browser in separate thread
        browser_thread = threading.Thread(target=open_browser_delayed, daemon=True)
        browser_thread.start()
        
        # Start Flask app
        app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
        
    except KeyboardInterrupt:
        print("\nApplication stopped by user.")
    except Exception as e:
        print(f"\nError starting application: {e}")
        print("Please check that all dependencies are installed.")
        input("Press Enter to exit...")
    finally:
        # Clean up
        try:
            if hasattr(detection_system, 'cap') and detection_system.cap:
                detection_system.cap.release()
        except:
            pass
        print("Application closed.")

if __name__ == "__main__":
    main()
