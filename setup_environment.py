#!/usr/bin/env python3
"""
Setup script for AI Video Production Pipeline
Checks and installs necessary dependencies
"""

import subprocess
import sys
import os

def check_and_install_package(package_name, import_name=None):
    """Check if a package is installed, install if not"""
    if import_name is None:
        import_name = package_name.replace('-', '_')
    
    try:
        __import__(import_name)
        print(f"✅ {package_name} is already installed")
        return True
    except ImportError:
        print(f"📦 Installing {package_name}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
            print(f"✅ {package_name} installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {package_name}: {e}")
            return False

def check_ffmpeg():
    """Check if FFmpeg is available"""
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        print("✅ FFmpeg is available")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ FFmpeg not found")
        print("💡 Please install FFmpeg:")
        print("   macOS: brew install ffmpeg")
        print("   Ubuntu: sudo apt install ffmpeg")
        print("   Windows: Download from https://ffmpeg.org/")
        return False

def setup_environment():
    """Set up the complete environment"""
    print("🔧 Setting up AI Video Production Pipeline Environment")
    print("=" * 60)
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("❌ Python 3.7+ required")
        return False
    print(f"✅ Python {sys.version.split()[0]} detected")
    
    # Required packages
    packages = [
        ("google-genai", "google.genai"),
        ("Pillow", "PIL"),
        ("pathlib", "pathlib"),  # Usually built-in
    ]
    
    all_good = True
    for package, import_name in packages:
        if not check_and_install_package(package, import_name):
            all_good = False
    
    # Check FFmpeg
    if not check_ffmpeg():
        print("⚠️ FFmpeg is required for video combination")
        all_good = False
    
    # Check API key
    api_key = os.getenv('GOOGLE_API_KEY', 'AIzaSyA_BBd3iEOUWkz_NsKZxssSYdLIUZNfWtY')
    if api_key:
        print("✅ Google API key configured")
    else:
        print("⚠️ No Google API key found")
    
    print("\n" + "=" * 60)
    if all_good:
        print("🎉 Environment setup complete!")
        print("🚀 You can now run: python demo_pipeline.py")
    else:
        print("❌ Environment setup incomplete")
        print("Please fix the issues above before running the pipeline")
    
    return all_good

if __name__ == "__main__":
    setup_environment() 