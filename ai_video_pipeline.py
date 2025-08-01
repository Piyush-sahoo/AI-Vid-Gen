#!/usr/bin/env python3
"""
AI Video Production Pipeline
Implements the complete workflow: User Prompt → Prompt Improvement → Planning → Image Generation → Video Generation → Video Combination
"""

import time
import os
import json
import subprocess
from datetime import datetime
from pathlib import Path
from google import genai
from google.genai import types
import argparse
import sys
import base64
from typing import List, Dict, Any

class AIVideoProductionPipeline:
    def __init__(self, api_key):
        """
        Initialize the AI Video Production Pipeline
        
        Args:
            api_key (str): Google Gemini API key
        """
        if not api_key:
            raise ValueError("API key is required.")
        self.api_key = api_key
        self.client = None
        self.project_id = None
        self.output_dir = None
        self._initialize_client()
        self._setup_output_directory()
    
    def _initialize_client(self):
        """Initialize the Gemini client with the API key"""
        try:
            os.environ['GOOGLE_API_KEY'] = self.api_key
            self.client = genai.Client()
            print("✅ Gemini client initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing client: {e}")
            sys.exit(1)
    
    def _setup_output_directory(self):
        """Create output directory for the project"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.project_id = f"ai_video_project_{timestamp}"
        self.output_dir = Path(f"projects/{self.project_id}")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        (self.output_dir / "images").mkdir(exist_ok=True)
        (self.output_dir / "videos").mkdir(exist_ok=True)
        (self.output_dir / "final").mkdir(exist_ok=True)
        
        print(f"📁 Project directory created: {self.output_dir}")
    
    def improve_prompt(self, user_prompt: str) -> str:
        """
        Step 1: Use Gemini 2.5 Pro to improve the user prompt
        
        Args:
            user_prompt (str): Original user prompt
            
        Returns:
            str: Improved prompt
        """
        try:
            print("🔄 Step 1: Improving user prompt...")
            
            improvement_prompt = f"""
            You are an expert prompt engineer specializing in AI video generation. 
            Your task is to take a user's basic prompt and enhance it to create more compelling, 
            detailed, and cinematic video content.
            
            Original user prompt: "{user_prompt}"
            
            Please improve this prompt by:
            1. Adding cinematic details (camera angles, lighting, atmosphere)
            2. Enhancing visual descriptions (colors, textures, movement)
            3. Including emotional tone and mood
            4. Adding technical cinematography terms where appropriate
            5. Making it more specific and actionable for AI video generation
            
            Return only the improved prompt, nothing else.
            """
            
            response = self.client.models.generate_content(
                model="gemini-2.0-flash-exp",
                contents=improvement_prompt
            )
            
            improved_prompt = response.text.strip()
            print(f"✅ Improved prompt: {improved_prompt}")
            
            # Save to project file
            with open(self.output_dir / "improved_prompt.txt", "w") as f:
                f.write(improved_prompt)
            
            return improved_prompt
            
        except Exception as e:
            print(f"❌ Error improving prompt: {e}")
            return user_prompt
    
    def plan_campaign(self, improved_prompt: str) -> Dict[str, Any]:
        """
        Step 2: Use Gemini 2.5 Pro to plan the video campaign
        
        Args:
            improved_prompt (str): Improved prompt from step 1
            
        Returns:
            dict: Campaign plan with image and video prompts
        """
        try:
            print("📋 Step 2: Planning video campaign...")
            
            planning_prompt = f"""
            You are a master cinematographer and creative director planning a cohesive AI-generated video campaign. 
            Your goal is to create a seamless, cinematic narrative with smooth transitions and contextual continuity.
            
            Based on the following improved prompt, create a detailed plan for generating 5 sequential scenes 
            that tell a complete visual story with natural flow and transitions.
            
            Improved prompt: "{improved_prompt}"
            
            IMPORTANT GUIDELINES:
            1. Each scene should build upon the previous one with clear narrative progression
            2. Maintain visual consistency (lighting, color palette, character appearance, environment)
            3. Design smooth transitions that connect scenes naturally
            4. Each image prompt should reference visual elements from the previous scene
            5. Video animation prompts should describe how to transition FROM the previous scene
            6. Use cinematic techniques: establishing shots, close-ups, reaction shots, etc.
            
            Create a plan with this structure:
            {{
                "campaign_concept": "2-3 sentences describing the complete narrative arc",
                "visual_style": "consistent visual elements: lighting, color palette, mood",
                "scenes": [
                    {{
                        "id": 1,
                        "type": "establishing_shot|close_up|medium_shot|wide_shot",
                        "image_prompt": "detailed prompt that maintains continuity with previous scene",
                        "description": "what this scene represents in the story",
                        "visual_elements": "key visual elements that should carry to next scene",
                        "emotional_state": "character's emotional progression"
                    }},
                    ...
                ],
                "videos": [
                    {{
                        "id": 1,
                        "animation_prompt": "how to animate this scene with smooth transition from previous",
                        "duration": 8,
                        "transition_type": "fade_in|crossfade|cut|push|zoom",
                        "transition_description": "detailed description of how this connects to next scene",
                        "camera_movement": "specific camera movements and focus changes"
                    }},
                    ...
                ],
                "transitions": [
                    {{
                        "from_scene": 1,
                        "to_scene": 2,
                        "method": "crossfade|fade|zoom_transition|pan",
                        "duration": 1.0,
                        "description": "how scenes connect visually and narratively"
                    }},
                    ...
                ],
                "style_consistency": "detailed guidelines for maintaining visual coherence"
            }}
            
            Ensure each scene has clear purpose in the narrative and smooth visual/emotional transitions.
            Make the story feel like a single, cohesive cinematic moment rather than separate shots.
            """
            
            response = self.client.models.generate_content(
                model="gemini-2.0-flash-exp",
                contents=planning_prompt
            )
            
            # Extract JSON from response
            response_text = response.text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:-3]
            elif response_text.startswith("```"):
                response_text = response_text[3:-3]
            
            campaign_plan = json.loads(response_text)
            print(f"✅ Campaign planned: {campaign_plan['campaign_concept']}")
            
            # Save campaign plan
            with open(self.output_dir / "campaign_plan.json", "w") as f:
                json.dump(campaign_plan, f, indent=2)
            
            return campaign_plan
            
        except Exception as e:
            print(f"❌ Error planning campaign: {e}")
            # Return a fallback plan with better structure
            return {
                "campaign_concept": "Cohesive narrative progression from improved prompt",
                "visual_style": "Consistent cinematic style with natural lighting and muted colors",
                "scenes": [{"id": 1, "image_prompt": improved_prompt, "description": "Main scene", "type": "medium_shot"}],
                "videos": [{"id": 1, "animation_prompt": f"Smooth animation: {improved_prompt}", "duration": 8, "transition_type": "fade_in"}],
                "transitions": [],
                "style_consistency": "Maintain consistent visual elements throughout"
            }
    
    def generate_images(self, campaign_plan: Dict[str, Any]) -> List[str]:
        """
        Step 3: Generate images using Imagen 3 with contextual continuity
        
        Args:
            campaign_plan (dict): Campaign plan from step 2
            
        Returns:
            list: List of generated image file paths
        """
        try:
            print("🖼️ Step 3: Generating images with Imagen 3...")
            print(f"🎨 Visual Style: {campaign_plan.get('visual_style', 'Consistent cinematic style')}")
            
            image_paths = []
            scenes = campaign_plan.get("scenes", campaign_plan.get("images", []))
            previous_elements = ""
            
            for i, scene in enumerate(scenes):
                scene_id = scene['id']
                scene_type = scene.get('type', 'medium_shot')
                print(f"🎬 Generating {scene_type} {scene_id}: {scene['description']}")
                
                # Build contextual prompt that references previous scene
                base_prompt = scene['image_prompt']
                if i > 0 and previous_elements:
                    contextual_prompt = f"{base_prompt} [CONTINUITY: Maintain visual consistency with {previous_elements}. Same lighting conditions, color palette, and environmental atmosphere.]"
                else:
                    contextual_prompt = f"{base_prompt} [STYLE: {campaign_plan.get('visual_style', '')}]"
                
                try:
                    response = self.client.models.generate_images(
                        model="imagen-3.0-generate-002",
                        prompt=contextual_prompt,
                        config=types.GenerateImagesConfig(
                            aspect_ratio="16:9",
                            number_of_images=1,
                            safety_filter_level="block_low_and_above",
                            person_generation="allow_adult"
                        )
                    )
                    
                    # Save the generated image
                    image_filename = f"scene_{scene_id:02d}_{scene_type}.png"
                    image_path = self.output_dir / "images" / image_filename
                    
                    # Save image bytes
                    with open(image_path, "wb") as f:
                        f.write(response.generated_images[0].image.image_bytes)
                    
                    image_paths.append(str(image_path))
                    print(f"✅ Scene {scene_id} saved: {image_path}")
                    
                    # Store visual elements for next scene continuity
                    previous_elements = scene.get('visual_elements', 'previous scene elements')
                    
                    # Small delay between requests
                    time.sleep(2)
                    
                except Exception as img_error:
                    print(f"❌ Error generating scene {scene_id}: {img_error}")
                    continue
            
            print(f"✅ Generated {len(image_paths)} images with narrative continuity")
            return image_paths
            
        except Exception as e:
            print(f"❌ Error in image generation process: {e}")
            return []
    
    def generate_videos(self, campaign_plan: Dict[str, Any], image_paths: List[str]) -> List[str]:
        """
        Step 4: Generate videos using Veo 2 with smooth transitions
        
        Args:
            campaign_plan (dict): Campaign plan from step 2
            image_paths (list): List of generated image paths
            
        Returns:
            list: List of generated video file paths
        """
        try:
            print("🎬 Step 4: Generating videos with Veo 2...")
            
            video_paths = []
            video_specs = campaign_plan.get("videos", [])
            scenes = campaign_plan.get("scenes", campaign_plan.get("images", []))
            
            for i, (video_spec, image_path) in enumerate(zip(video_specs, image_paths)):
                video_id = video_spec['id']
                scene = scenes[i] if i < len(scenes) else {}
                transition_type = video_spec.get('transition_type', 'smooth')
                
                print(f"🎥 Generating video {video_id} ({transition_type}) from: {Path(image_path).name}")
                
                try:
                    # Load image
                    with open(image_path, 'rb') as img_file:
                        image_data = img_file.read()
                    
                    # Create image object for Veo 2
                    image_obj = types.Image(
                        image_bytes=image_data,
                        mime_type="image/png"
                    )
                    
                    # Build enhanced animation prompt with transition context
                    base_animation = video_spec.get('animation_prompt', f"Animate this scene naturally")
                    camera_movement = video_spec.get('camera_movement', 'subtle handheld movement')
                    transition_desc = video_spec.get('transition_description', '')
                    
                    enhanced_prompt = f"{base_animation}. {camera_movement}. "
                    
                    if i > 0:  # Not the first scene
                        enhanced_prompt += f"This scene should flow naturally from the previous scene. {transition_desc} "
                    
                    if i < len(video_specs) - 1:  # Not the last scene
                        enhanced_prompt += f"End this scene in a way that transitions smoothly to the next scene. "
                    
                    enhanced_prompt += f"Maintain consistent lighting, color palette, and atmospheric conditions throughout."
                    
                    # Configure video generation
                    config = types.GenerateVideosConfig(
                        person_generation="allow_adult",
                        aspect_ratio="16:9",
                        duration_seconds=min(video_spec.get("duration", 8), 8),
                        number_of_videos=1
                    )
                    
                    # Generate video
                    operation = self.client.models.generate_videos(
                        model="veo-2.0-generate-001",
                        prompt=enhanced_prompt,
                        image=image_obj,
                        config=config
                    )
                    
                    # Wait for video generation
                    print(f"⏳ Generating video {video_id}... This may take 2-6 minutes...")
                    while not operation.done:
                        time.sleep(20)
                        operation = self.client.operations.get(operation)
                        print("⏳ Still generating...")
                    
                    # Save generated video
                    if operation.response and operation.response.generated_videos:
                        scene_type = scene.get('type', 'scene')
                        video_filename = f"video_{video_id:02d}_{scene_type}_{transition_type}.mp4"
                        video_path = self.output_dir / "videos" / video_filename
                        
                        generated_video = operation.response.generated_videos[0]
                        
                        # Download video file - fixed method call
                        video_bytes = self.client.files.download(file=generated_video.video)
                        with open(video_path, 'wb') as f:
                            f.write(video_bytes)
                        
                        video_paths.append(str(video_path))
                        print(f"✅ Video {video_id} ({transition_type}) saved: {video_path}")
                    else:
                        print(f"❌ No video generated for scene {video_id}")
                    
                except Exception as vid_error:
                    print(f"❌ Error generating video {video_id}: {vid_error}")
                    if "FAILED_PRECONDITION" in str(vid_error) or "billing" in str(vid_error).lower():
                        print("💡 Note: Veo 2 requires Google Cloud Platform billing to be enabled.")
                        print("💡 Please set up GCP billing or use a different video generation method.")
                    continue
            
            print(f"✅ Generated {len(video_paths)} videos with smooth transitions")
            return video_paths
            
        except Exception as e:
            print(f"❌ Error in video generation process: {e}")
            return []
    
    def combine_videos(self, video_paths: List[str], campaign_plan: Dict[str, Any]) -> str:
        """
        Step 5: Combine videos into a single final video with smooth transitions
        
        Args:
            video_paths (list): List of generated video paths
            campaign_plan (dict): Campaign plan for transition info
            
        Returns:
            str: Path to final combined video
        """
        try:
            print("🎞️ Step 5: Combining videos with cinematic transitions...")
            
            if not video_paths:
                print("❌ No videos to combine")
                return None
            
            final_video_path = self.output_dir / "final" / "final_video.mp4"
            transitions = campaign_plan.get("transitions", [])
            
            if len(video_paths) == 1:
                # Single video - just copy it
                import shutil
                shutil.copy2(video_paths[0], final_video_path)
                print(f"✅ Single video copied as final: {final_video_path}")
                return str(final_video_path)
            
            # Use FFmpeg with crossfade transitions for smoother flow
            print("🔧 Creating cinematic transitions with FFmpeg...")
            
            # Build FFmpeg command with crossfade transitions
            ffmpeg_inputs = []
            filter_complex = []
            
            # Add all input videos
            for i, video_path in enumerate(video_paths):
                ffmpeg_inputs.extend(["-i", video_path])
            
            # Create crossfade transitions between videos
            transition_duration = 0.5  # 0.5 second crossfade
            current_output = "0:v"
            current_audio = "0:a"
            
            for i in range(1, len(video_paths)):
                transition = transitions[i-1] if i-1 < len(transitions) else {}
                method = transition.get("method", "crossfade")
                duration = transition.get("duration", 0.5)
                
                if method == "crossfade":
                    # Video crossfade
                    filter_complex.append(f"[{current_output}][{i}:v]xfade=transition=fade:duration={duration}:offset=7.5[v{i}]")
                    # Audio crossfade
                    filter_complex.append(f"[{current_audio}][{i}:a]acrossfade=d={duration}[a{i}]")
                    current_output = f"v{i}"
                    current_audio = f"a{i}"
                else:
                    # Simple concatenation fallback
                    pass
            
            if filter_complex:
                # Build complete FFmpeg command with transitions
                ffmpeg_cmd = [
                    "ffmpeg", "-y"
                ] + ffmpeg_inputs + [
                    "-filter_complex", ";".join(filter_complex),
                    "-map", f"[{current_output}]",
                    "-map", f"[{current_audio}]",
                    "-c:v", "libx264",
                    "-c:a", "aac",
                    "-preset", "medium",
                    "-crf", "23",
                    str(final_video_path)
                ]
                
                print("🎬 Applying crossfade transitions...")
                result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    print(f"✅ Final video with transitions created: {final_video_path}")
                    return str(final_video_path)
                else:
                    print(f"⚠️ Transition failed, trying simple concatenation...")
                    print(f"FFmpeg error: {result.stderr}")
            
            # Fallback to simple concatenation
            filelist_path = self.output_dir / "final" / "filelist.txt"
            
            with open(filelist_path, "w") as f:
                for video_path in video_paths:
                    f.write(f"file '{os.path.abspath(video_path)}'\n")
            
            # Simple concatenation
            ffmpeg_cmd = [
                "ffmpeg", "-y",
                "-f", "concat",
                "-safe", "0",
                "-i", str(filelist_path),
                "-c", "copy",
                str(final_video_path)
            ]
            
            print("🔧 Running simple video concatenation...")
            result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"✅ Final video created: {final_video_path}")
                return str(final_video_path)
            else:
                print(f"❌ FFmpeg error: {result.stderr}")
                return None
                
        except FileNotFoundError:
            print("❌ FFmpeg not found. Please install FFmpeg to combine videos.")
            print("💡 On macOS: brew install ffmpeg")
            print("💡 On Ubuntu: sudo apt install ffmpeg")
            
            # Fallback: return first video if only one exists
            if len(video_paths) == 1:
                return video_paths[0]
            return None
            
        except Exception as e:
            print(f"❌ Error combining videos: {e}")
            return None
    
    def generate_project_summary(self, campaign_plan: Dict[str, Any], final_video_path: str):
        """
        Generate a summary of the project
        
        Args:
            campaign_plan (dict): Campaign plan
            final_video_path (str): Path to final video
        """
        summary = {
            "project_id": self.project_id,
            "timestamp": datetime.now().isoformat(),
            "campaign_concept": campaign_plan.get("campaign_concept", ""),
            "total_images": len(campaign_plan.get("images", [])),
            "total_videos": len(campaign_plan.get("videos", [])),
            "final_video_path": final_video_path,
            "output_directory": str(self.output_dir)
        }
        
        with open(self.output_dir / "project_summary.json", "w") as f:
            json.dump(summary, f, indent=2)
        
        print("\n📊 PROJECT SUMMARY")
        print("=" * 50)
        print(f"Project ID: {summary['project_id']}")
        print(f"Concept: {summary['campaign_concept']}")
        print(f"Images Generated: {summary['total_images']}")
        print(f"Videos Generated: {summary['total_videos']}")
        print(f"Final Video: {summary['final_video_path']}")
        print(f"Output Directory: {summary['output_directory']}")
        print("=" * 50)
    
    def run_full_pipeline(self, user_prompt: str) -> str:
        """
        Run the complete AI video production pipeline
        
        Args:
            user_prompt (str): Original user prompt
            
        Returns:
            str: Path to final video or None if failed
        """
        try:
            print("🚀 Starting AI Video Production Pipeline")
            print("=" * 60)
            
            # Step 1: Improve prompt
            improved_prompt = self.improve_prompt(user_prompt)
            
            # Step 2: Plan campaign
            campaign_plan = self.plan_campaign(improved_prompt)
            
            # Step 3: Generate images
            image_paths = self.generate_images(campaign_plan)
            
            if not image_paths:
                print("❌ No images generated. Pipeline stopped.")
                return None
            
            # Step 4: Generate videos
            video_paths = self.generate_videos(campaign_plan, image_paths)
            
            if not video_paths:
                print("❌ No videos generated. Using images only.")
                # Could create a slideshow from images here
                return None
            
            # Step 5: Combine videos
            final_video_path = self.combine_videos(video_paths, campaign_plan)
            
            # Generate project summary
            self.generate_project_summary(campaign_plan, final_video_path)
            
            if final_video_path:
                print(f"\n🎉 Pipeline completed successfully!")
                print(f"📹 Final video: {final_video_path}")
            else:
                print("\n⚠️ Pipeline completed with issues. Check individual outputs.")
            
            return final_video_path
            
        except Exception as e:
            print(f"❌ Pipeline failed: {e}")
            return None

def main():
    """Main function with command line interface"""
    parser = argparse.ArgumentParser(description="AI Video Production Pipeline")
    parser.add_argument("--prompt", required=True,
                       help="User prompt for video generation")
    parser.add_argument("--api-key", required=True,
                       help="Gemini API key")
    
    args = parser.parse_args()
    
    # Initialize and run pipeline
    pipeline = AIVideoProductionPipeline(api_key=args.api_key)
    final_video = pipeline.run_full_pipeline(args.prompt)
    
    if final_video:
        print(f"\n✅ Success! Final video saved at: {final_video}")
    else:
        print("\n❌ Pipeline failed to complete successfully")

if __name__ == "__main__":
    main()
