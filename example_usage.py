#!/usr/bin/env python3
"""
Example usage of the Veo 2 Video Generator

This script demonstrates how to use the Veo2VideoGenerator class
for both text-to-video and image-to-video generation.
"""

from veo2_video_generator import Veo2VideoGenerator
import os
import argparse

def main():
    parser = argparse.ArgumentParser(description="Example usage of the Veo 2 Video Generator")
    parser.add_argument("--api-key", required=True, help="Gemini API key")
    args = parser.parse_args()

    print("🎬 Veo 2 Video Generator - Example Usage")
    print("=" * 50)
    
    # Initialize the generator with the hardcoded API key
    generator = Veo2VideoGenerator(api_key=args.api_key)
    
    # Example 1: Text-to-Video Generation
    print("\n🎭 Example 1: Text-to-Video Generation")
    print("-" * 40)
    
    text_prompt = """
    Cinematic close-up shot of morning dewdrops on a spider web, 
    with golden sunlight filtering through the background. 
    The camera slowly pulls focus to reveal a peaceful garden. 
    Soft, natural lighting with shallow depth of field. 
    Documentary nature style, serene and tranquil atmosphere.
    """
    
    print(f"Prompt: {text_prompt.strip()}")
    
    try:
        videos = generator.generate_text_to_video(
            prompt=text_prompt.strip(),
            aspect_ratio="16:9",
            duration_seconds=6,
            negative_prompt="people, cars, buildings, text, logos"
        )
        
        if videos:
            print(f"✅ Generated {len(videos)} video(s) from text prompt")
            for video in videos:
                print(f"   📁 {video}")
        else:
            print("❌ Failed to generate video from text")
            
    except Exception as e:
        print(f"❌ Error in text-to-video generation: {e}")
    
    # Example 2: Another Text-to-Video with different style
    print("\n🎨 Example 2: Artistic Style Video")
    print("-" * 40)
    
    artistic_prompt = """
    Slow motion shot of colorful paint drops falling into clear water, 
    creating beautiful abstract patterns. The colors blend and swirl 
    creating mesmerizing fluid dynamics. High contrast lighting, 
    artistic macro photography style, vibrant colors against black background.
    """
    
    print(f"Prompt: {artistic_prompt.strip()}")
    
    try:
        videos = generator.generate_text_to_video(
            prompt=artistic_prompt.strip(),
            aspect_ratio="9:16",  # Portrait for social media
            duration_seconds=5,
            number_of_videos=1
        )
        
        if videos:
            print(f"✅ Generated {len(videos)} artistic video(s)")
            for video in videos:
                print(f"   📁 {video}")
        else:
            print("❌ Failed to generate artistic video")
            
    except Exception as e:
        print(f"❌ Error in artistic video generation: {e}")
    
    # Example 3: Image-to-Video (only if image file exists)
    print("\n🖼️ Example 3: Image-to-Video Generation")
    print("-" * 40)
    
    # Check if example image exists
    example_image = "example_image.jpg"
    if os.path.exists(example_image):
        print(f"Found image: {example_image}")
        
        image_prompt = "Gentle breeze making leaves rustle and creating natural movement"
        
        try:
            videos = generator.generate_image_to_video(
                image_path=example_image,
                prompt=image_prompt,
                aspect_ratio="16:9",
                duration_seconds=6
            )
            
            if videos:
                print(f"✅ Generated {len(videos)} video(s) from image")
                for video in videos:
                    print(f"   📁 {video}")
            else:
                print("❌ Failed to generate video from image")
                
        except Exception as e:
            print(f"❌ Error in image-to-video generation: {e}")
    else:
        print(f"⚠️ Example image '{example_image}' not found")
        print("   To test image-to-video, add an image file named 'example_image.jpg'")
    
    # Example 4: Product/Commercial Style Video
    print("\n🛍️ Example 4: Product Showcase Video")
    print("-" * 40)
    
    product_prompt = """
    Elegant product shot of a modern smartphone on a minimalist white desk. 
    Soft studio lighting creates gentle shadows. The phone screen displays 
    a colorful abstract wallpaper. Camera slowly rotates around the device, 
    showcasing its sleek design. Premium commercial photography style, 
    clean and professional aesthetic.
    """
    
    print(f"Prompt: {product_prompt.strip()}")
    
    try:
        videos = generator.generate_text_to_video(
            prompt=product_prompt.strip(),
            aspect_ratio="16:9",
            duration_seconds=7,
            negative_prompt="people, hands, clutter, text, brand logos"
        )
        
        if videos:
            print(f"✅ Generated {len(videos)} product video(s)")
            for video in videos:
                print(f"   📁 {video}")
        else:
            print("❌ Failed to generate product video")
            
    except Exception as e:
        print(f"❌ Error in product video generation: {e}")
    
    print("\n🎉 Example usage completed!")
    print("\n💡 Tips for better results:")
    print("   • Use detailed, descriptive prompts")
    print("   • Include camera movement terms (aerial, tracking, close-up)")
    print("   • Specify lighting and atmosphere")
    print("   • Use negative prompts to avoid unwanted elements")
    print("   • Experiment with different aspect ratios and durations")

if __name__ == "__main__":
    main()
