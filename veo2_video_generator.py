import time
import os
from google import genai
from google.genai import types
from PIL import Image
import argparse
import sys
import base64

class Veo2VideoGenerator:
    def __init__(self, api_key):
        """
        Initialize the Veo 2 Video Generator
        
        Args:
            api_key (str): Google Gemini API key
        """
        if not api_key:
            raise ValueError("API key is required.")
        self.api_key = api_key
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the Gemini client with the API key"""
        try:
            # Set the API key as environment variable
            os.environ['GOOGLE_API_KEY'] = self.api_key
            self.client = genai.Client()
            print("✅ Gemini client initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing client: {e}")
            sys.exit(1)
    
    def generate_text_to_video(self, prompt, aspect_ratio="16:9", person_generation="dont_allow", 
                             duration_seconds=6, number_of_videos=1, negative_prompt=None):
        """
        Generate video from text prompt using Veo 2
        
        Args:
            prompt (str): Text description for video generation
            aspect_ratio (str): "16:9" for landscape or "9:16" for portrait
            person_generation (str): "dont_allow", "allow_adult", or "allow_all"
            duration_seconds (int): Video duration between 5-8 seconds
            number_of_videos (int): Number of videos to generate (1 or 2)
            negative_prompt (str): Optional negative prompt for what to avoid
        
        Returns:
            list: List of generated video file paths
        """
        try:
            print(f"🎬 Starting text-to-video generation...")
            print(f"📝 Prompt: {prompt}")
            print(f"📏 Aspect Ratio: {aspect_ratio}")
            print(f"⏱️ Duration: {duration_seconds} seconds")
            
            config = types.GenerateVideosConfig(
                person_generation=person_generation,
                aspect_ratio=aspect_ratio,
                duration_seconds=duration_seconds,
                number_of_videos=number_of_videos
            )
            
            # Add negative prompt if provided
            kwargs = {
                "model": "veo-2.0-generate-001",
                "prompt": prompt,
                "config": config
            }
            
            if negative_prompt:
                kwargs["negative_prompt"] = negative_prompt
                print(f"🚫 Negative prompt: {negative_prompt}")
            
            operation = self.client.models.generate_videos(**kwargs)
            
            # Wait for video generation to complete
            print("⏳ Generating video... This may take 2-6 minutes...")
            while not operation.done:
                time.sleep(20)
                operation = self.client.operations.get(operation)
                print("⏳ Still generating...")
            
            # Save generated videos
            video_paths = []
            for n, generated_video in enumerate(operation.response.generated_videos):
                filename = f"veo2_text_video_{int(time.time())}_{n}.mp4"
                self.client.files.download(file=generated_video.video)
                generated_video.video.save(filename)
                video_paths.append(filename)
                print(f"✅ Video saved: {filename}")
            
            return video_paths
            
        except Exception as e:
            print(f"❌ Error generating text-to-video: {e}")
            return []
    
    def generate_image_to_video(self, image_path, prompt="", aspect_ratio="16:9", 
                              person_generation="dont_allow", duration_seconds=6, 
                              number_of_videos=1):
        """
        Generate video from image using Veo 2
        
        Args:
            image_path (str): Path to the input image
            prompt (str): Optional text prompt for animation style
            aspect_ratio (str): "16:9" for landscape or "9:16" for portrait
            person_generation (str): "dont_allow", "allow_adult", or "allow_all"
            duration_seconds (int): Video duration between 5-8 seconds
            number_of_videos (int): Number of videos to generate (1 or 2)
        
        Returns:
            list: List of generated video file paths
        """
        try:
            print(f"🖼️ Starting image-to-video generation...")
            print(f"📁 Image: {image_path}")
            if prompt:
                print(f"📝 Prompt: {prompt}")
            
            # Load and validate image
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Image file not found: {image_path}")
            
            # Load image using PIL to ensure compatibility
            with Image.open(image_path) as img:
                # Convert to RGB if necessary
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Create a temporary file path for the processed image
                temp_image_path = f"temp_image_{int(time.time())}.jpg"
                img.save(temp_image_path, "JPEG")
            
            config = types.GenerateVideosConfig(
                person_generation=person_generation,
                aspect_ratio=aspect_ratio,
                duration_seconds=duration_seconds,
                number_of_videos=number_of_videos
            )
            
            # Read image as bytes and encode as base64
            with open(temp_image_path, 'rb') as img_file:
                image_data = img_file.read()
                image_base64 = base64.b64encode(image_data).decode('utf-8')
            
            # Use the types.Image class for proper image format
            image_obj = types.Image(
                image_bytes=image_data,
                mime_type="image/jpeg"
            )
            
            operation = self.client.models.generate_videos(
                model="veo-2.0-generate-001",
                prompt=prompt if prompt else "Animate this image with natural movement",
                image=image_obj,
                config=config
            )
            
            # Clean up temporary image
            os.remove(temp_image_path)
            
            # Wait for video generation to complete
            print("⏳ Generating video... This may take 2-6 minutes...")
            while not operation.done:
                time.sleep(20)
                operation = self.client.operations.get(operation)
                print("⏳ Still generating...")
            
            # Save generated videos
            video_paths = []
            for n, generated_video in enumerate(operation.response.generated_videos):
                filename = f"veo2_image_video_{int(time.time())}_{n}.mp4"
                self.client.files.download(file=generated_video.video)
                generated_video.video.save(filename)
                video_paths.append(filename)
                print(f"✅ Video saved: {filename}")
            
            return video_paths
            
        except Exception as e:
            print(f"❌ Error generating image-to-video: {e}")
            return []
    
    def get_operation_status(self, operation):
        """Check the status of a video generation operation"""
        try:
            status = self.client.operations.get(operation)
            return status.done, status
        except Exception as e:
            print(f"❌ Error checking operation status: {e}")
            return False, None

def main():
    """Main function with command line interface"""
    parser = argparse.ArgumentParser(description="Generate videos using Google Veo 2 API")
    parser.add_argument("--mode", choices=["text", "image"], required=True,
                       help="Generation mode: 'text' for text-to-video or 'image' for image-to-video")
    parser.add_argument("--prompt", required=True,
                       help="Text prompt for video generation")
    parser.add_argument("--image", help="Path to input image (required for image mode)")
    parser.add_argument("--aspect-ratio", choices=["16:9", "9:16"], default="16:9",
                       help="Video aspect ratio")
    parser.add_argument("--duration", type=int, choices=range(5, 9), default=6,
                       help="Video duration in seconds (5-8)")
    parser.add_argument("--person-generation", choices=["dont_allow", "allow_adult", "allow_all"],
                       default="dont_allow", help="Person generation policy")
    parser.add_argument("--num-videos", type=int, choices=[1, 2], default=1,
                       help="Number of videos to generate")
    parser.add_argument("--negative-prompt", help="Negative prompt (text mode only)")
    parser.add_argument("--api-key", required=True,
                       help="Gemini API key")
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.mode == "image" and not args.image:
        print("❌ Image path is required for image-to-video mode")
        sys.exit(1)
    
    # Initialize generator
    print("🚀 Initializing Veo 2 Video Generator...")
    generator = Veo2VideoGenerator(api_key=args.api_key)
    
    # Generate videos based on mode
    if args.mode == "text":
        videos = generator.generate_text_to_video(
            prompt=args.prompt,
            aspect_ratio=args.aspect_ratio,
            person_generation=args.person_generation,
            duration_seconds=args.duration,
            number_of_videos=args.num_videos,
            negative_prompt=args.negative_prompt
        )
    else:  # image mode
        videos = generator.generate_image_to_video(
            image_path=args.image,
            prompt=args.prompt,
            aspect_ratio=args.aspect_ratio,
            person_generation=args.person_generation,
            duration_seconds=args.duration,
            number_of_videos=args.num_videos
        )
    
    if videos:
        print(f"\n🎉 Successfully generated {len(videos)} video(s):")
        for video in videos:
            print(f"   📁 {video}")
    else:
        print("\n❌ No videos were generated")

# Example usage functions
def example_text_to_video(api_key):
    """Example: Generate video from text prompt"""
    generator = Veo2VideoGenerator(api_key=api_key)
    
    prompt = """
    Cinematic aerial shot of a majestic waterfall cascading down moss-covered rocks 
    in a lush tropical rainforest. Golden sunlight filters through the canopy, 
    creating dappled light on the water. Gentle mist rises from the pool below. 
    The camera slowly pulls back to reveal the full height of the waterfall. 
    Natural documentary style, 4K quality, peaceful and serene atmosphere.
    """
    
    videos = generator.generate_text_to_video(
        prompt=prompt,
        aspect_ratio="16:9",
        duration_seconds=7,
        negative_prompt="people, artificial structures, text, logos"
    )
    
    return videos

def example_image_to_video(api_key):
    """Example: Generate video from image (requires image file)"""
    generator = Veo2VideoGenerator(api_key=api_key)
    
    # This would work if you have an image file
    image_path = "example_image.jpg"
    prompt = "Gentle breeze making leaves rustle and flowers sway naturally"
    
    if os.path.exists(image_path):
        videos = generator.generate_image_to_video(
            image_path=image_path,
            prompt=prompt,
            aspect_ratio="16:9",
            duration_seconds=6
        )
        return videos
    else:
        print(f"Example image not found: {image_path}")
        return []

if __name__ == "__main__":
    main()
