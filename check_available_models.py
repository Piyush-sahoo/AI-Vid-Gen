#!/usr/bin/env python3
"""
Check available models in the Gemini API
"""

import os
from google import genai
import argparse

def check_available_models(api_key):
    """Check what models are available"""
    try:
        # Set up the client
        os.environ['GOOGLE_API_KEY'] = api_key
        client = genai.Client()
        
        print("🔍 Checking available models...")
        print("=" * 60)
        
        # List all available models
        models = client.models.list()
        
        image_models = []
        video_models = []
        text_models = []
        
        for model in models:
            model_name = model.name
            if "imagen" in model_name.lower():
                image_models.append(model_name)
            elif "veo" in model_name.lower():
                video_models.append(model_name)
            elif any(x in model_name.lower() for x in ["gemini", "text", "chat"]):
                text_models.append(model_name)
        
        print("📝 Text/Chat Models:")
        for model in text_models:
            print(f"  - {model}")
        
        print("\n🖼️ Image Generation Models:")
        if image_models:
            for model in image_models:
                print(f"  - {model}")
        else:
            print("  - No image models found")
        
        print("\n🎬 Video Generation Models:")
        if video_models:
            for model in video_models:
                print(f"  - {model}")
        else:
            print("  - No video models found")
        
        print("\n🔧 All Available Models:")
        for model in models:
            print(f"  - {model.name}")
            if hasattr(model, 'description') and model.description:
                print(f"    Description: {model.description}")
            if hasattr(model, 'supported_generation_methods'):
                print(f"    Methods: {', '.join(model.supported_generation_methods)}")
        
    except Exception as e:
        print(f"❌ Error checking models: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Check available models in the Gemini API")
    parser.add_argument("--api-key", required=True, help="Gemini API key")
    args = parser.parse_args()
    check_available_models(args.api_key)
