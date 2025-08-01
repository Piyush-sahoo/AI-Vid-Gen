#!/usr/bin/env python3
"""
Demo script for the AI Video Production Pipeline
Tests the complete workflow with the frustrated businessman scenario
"""

from ai_video_pipeline import AIVideoProductionPipeline
import argparse

def main():
    parser = argparse.ArgumentParser(description="AI Video Production Pipeline Demo")
    parser.add_argument("--api-key", required=T, help="Gemini API key")
    args = parser.parse_args()
    print("🚀 AI Video Production Pipeline Demo")
    print("=" * 60)
    
    # The user's original prompt
    user_prompt = """
    hyper-kinetic Porsche commercial with no dialogue—just engine roars and a driving score:

 Close-up on a roaring flat-six engine starting; tachometer needle slams into the red, exhaust crackles.  
 Whip-pan side profile of a gleaming Porsche 911 Carrera carving through tight mountain switchbacks at golden hour, dust trailing behind.  
 Low interior POV—hands shifting gears, tires gripping asphalt, speedometer climbing as streetlights blur.  
 Drone shot rising overhead, the car accelerating out of a tunnel into twilight, city skyline glowing.  
 Static wide shot on a clifftop overlook; the Porsche idles, headlights pierce dusk—Porsche crest fades in with the tagline:  
“Porsche. Driven by Passion.”  

Style: rapid cuts, seamless camera moves, natural-to-warm light transition, visceral engine and tire sounds building to a cinematic crescendo.```

    """
    
    print(f"Original Prompt: {user_prompt.strip()}")
    print("\n" + "=" * 60)
    
    # Initialize the pipeline
    pipeline = AIVideoProductionPipeline(api_key=args.api_key)
    
    # Run the complete pipeline
    try:
        final_video = pipeline.run_full_pipeline(user_prompt.strip())
        
        if final_video:
            print(f"\n🎉 SUCCESS! Video production completed!")
            print(f"📹 Final video saved at: {final_video}")
            print(f"📁 Project directory: {pipeline.output_dir}")
        else:
            print(f"\n⚠️ Pipeline completed with issues.")
            print(f"📁 Check project directory for partial results: {pipeline.output_dir}")
            
    except Exception as e:
        print(f"\n❌ Pipeline failed: {e}")
        print(f"📁 Project directory: {pipeline.output_dir}")

if __name__ == "__main__":
    main()
