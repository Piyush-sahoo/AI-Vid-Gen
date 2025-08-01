#!/usr/bin/env python3
"""
Enhanced AI Video Production Pipeline Demo
Showcases improved narrative flow and smooth transitions
"""

from ai_video_pipeline import AIVideoProductionPipeline
import argparse

def main():
    parser = argparse.ArgumentParser(description="Enhanced AI Video Production Pipeline Demo")
    parser.add_argument("--api-key", required=True, help="Gemini API key")
    args = parser.parse_args()

    print("🎬 Enhanced AI Video Production Pipeline Demo")
    print("=" * 70)
    print("🌟 NEW FEATURES:")
    print("   ✨ Narrative continuity between scenes")
    print("   ✨ Contextual image generation")
    print("   ✨ Smooth video transitions")
    print("   ✨ Cinematic flow and storytelling")
    print("=" * 70)
    
    # The user's original prompt
    user_prompt = """
   Uber is launching a helicopter ride service — a premium, limited-access feature that extends its mission:
“Whatever the ride, Uber has you covered.”

The promo should begin with relatable, everyday commuting chaos: traffic jams, rain-soaked roads, last-minute emergencies, missed autos, and frustrated people. We follow multiple characters, each facing a transport crisis — all finding a solution through Uber.

The final scene should escalate the visual and emotional stakes by introducing something unexpected: a character booking and boarding an Uber Helicopter — seamlessly reinforcing that Uber isn’t just for roads anymore.

This should be a surprise, aspirational, cinematic twist — not a tech demo.
    """
    
    print(f"📝 Original Prompt: {user_prompt.strip()}")
    print("\n" + "=" * 70)
    
    # Initialize the enhanced pipeline
    pipeline = AIVideoProductionPipeline(api_key=args.api_key)
    
    # Run the complete enhanced pipeline
    try:
        print("🚀 Starting Enhanced Pipeline with Narrative Flow...")
        final_video = pipeline.run_full_pipeline(user_prompt.strip())
        
        if final_video:
            print(f"\n🎉 SUCCESS! Enhanced video production completed!")
            print(f"📹 Final video with smooth transitions: {final_video}")
            print(f"📁 Project directory: {pipeline.output_dir}")
            
            # Show what's been created
            print(f"\n📊 Enhanced Features Applied:")
            print(f"   ✅ Narrative continuity maintained across scenes")
            print(f"   ✅ Contextual image generation with visual consistency")
            print(f"   ✅ Enhanced video animations with transition context")
            print(f"   ✅ Cinematic transitions between scenes")
            print(f"   ✅ Cohesive storytelling flow")
            
        else:
            print(f"\n⚠️ Pipeline completed with issues.")
            print(f"📁 Check project directory for partial results: {pipeline.output_dir}")
            
    except Exception as e:
        print(f"\n❌ Pipeline failed: {e}")
        print(f"📁 Project directory: {pipeline.output_dir}")

if __name__ == "__main__":
    main()
