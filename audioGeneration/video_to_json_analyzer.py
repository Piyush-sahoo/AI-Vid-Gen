import google.generativeai as genai
import os
import json
import time
from pathlib import Path
import argparse

# --- Configuration ---
VIDEO_FILE_PATH_STR = r"C:\Users\piyush\CODE\ProjectAura\audioGeneration\blue_porche.mp4"
OUTPUT_JSON_PATH_STR = "output.json"
# Recommended model for video understanding. Gemini 1.5 Flash is faster and more cost-effective.
# For potentially higher quality but slower/more expensive results, consider "gemini-1.5-pro-latest".
MODEL_NAME = "gemini-2.5-pro-preview-05-06"  # Updated to the latest Gemini model as of October 2023


# --- Prompt Design ---
# This structure is based on the input.json example you provided.
EXAMPLE_JSON_STRUCTURE = """
{
    "advertisement_title": "INFERRED_VIDEO_TITLE",
    "video_duration_seconds": ACTUAL_VIDEO_DURATION_IN_SECONDS,
    "audio_elements": [
      {
        "id": "sfx_unique_event_name_1",
        "type": "SFX",
        "description": "Detailed description of the SFX, its characteristics, and context within the video.",
        "start_time": 0.0,
        "end_time": 0.0,
        "volume": "Low | Medium-Low | Medium | Medium-High | High"
      },
      {
        "id": "music_theme_description_2",
        "type": "Music",
        "description": "Description of the music piece, its mood, instrumentation, and how it evolves.",
        "start_time": 0.0,
        "end_time": 0.0,
        "volume": "Medium"
      },
      {
        "id": "vo_intro_narration_3",
        "type": "VoiceOver",
        "description": "Welcome to our exclusive preview.",
        "start_time": 5.2,
        "end_time": 8.1,
        "volume": "Medium-High"
      }
    ]
}
"""

PROMPT_TEXT = f"""
You are an expert audio-visual analyst. Your primary task is to meticulously analyze the provided video and generate a detailed JSON output mapping all discernible audio events. This map is crucial for reconstructing the video's soundscape. Pay close attention to the visual context to accurately identify and time sounds.

**Core Objective:** Create a comprehensive and precise audio event list.

**Video Analysis Guidelines:**

1.  **Holistic Video Understanding:**
    *   Thoroughly analyze both the visual and auditory components of the video.
    *   Identify the overall theme, narrative (if any), and key visual events. Use this understanding to infer the purpose and nature of sounds.

2.  **Comprehensive Sound Detection:**
    *   **SFX (Sound Effects):** Identify all distinct sound effects. This includes prominent sounds (e.g., car engine, door slam) and subtle **background sounds and ambient effects** (e.g., distant city hum, wind rustle, room tone, subtle electronic hums, Foley sounds like footsteps if clearly discernible).
    *   **Music:** Identify musical pieces, noting their mood, genre, and instrumentation.
    *   **VoiceOver:** Identify any spoken narration or dialogue that is clearly non-diegetic (i.e., not part of the on-screen characters' direct speech within the scene, but rather an overlay).

3.  **Granular and Accurate Timestamps:**
    *   Provide **highly precise start and end times** (in seconds, e.g., 12.345) for every single identified audio event.
    *   For continuous sounds (e.g., background music, persistent wind), capture their full duration within the video or segment.
    *   Ensure `end_time` is always greater than `start_time`.

4.  **Detailed and Contextual Descriptions:**
    *   **For "SFX":**
        *   Describe the sound's characteristics (e.g., "sharp metallic clank," "low rumbling engine," "gentle whoosh of wind").
        *   Explain its perceived source and its relationship to on-screen visual events or the inferred environment. For example, "sfx_footsteps_on_gravel" should correspond to visuals of someone walking on gravel.
        *   Specify its nature (e.g., continuous, intermittent, sudden, decaying).
        *   **Crucial:** The description MUST be concise and under 450 characters.
    *   **For "Music":**
        *   Describe the music's style, mood (e.g., "upbeat electronic," "somber orchestral piece," "tense ambient drone"), and prominent instrumentation.
        *   Note how it evolves if it changes significantly.
        *   **Crucial:** The description MUST be concise and under 450 characters.
    *   **For "VoiceOver":**
        *   The `description` field MUST contain *only* the **verbatim transcribed spoken dialogue**.
        *   Do NOT include any descriptive text about voice quality, emotion, or context in this field. Just the words spoken.
        *   The 450-character limit does not strictly apply if the dialogue is longer, but aim for reasonable segment lengths if a long voiceover needs to be broken down.

5.  **Type Classification:**
    *   Classify each element strictly as: "SFX", "Music", or "VoiceOver".

6.  **ID Naming Convention:**
    *   `id`: Create a concise, unique, and descriptive identifier using lowercase letters and underscores (e.g., "sfx_car_pass_by_fast", "music_main_theme_dynamic", "vo_narrator_opening_lines").

7.  **Volume Estimation:**
    *   `volume`: Estimate the perceived volume relative to other sounds in the video: "Low", "Medium-Low", "Medium", "Medium-High", "High".

**Overall Video Information:**

*   `advertisement_title`: Infer a suitable title for the video (e.g., "Porsche Taycan Coastal Drive Ad").
*   `video_duration_seconds`: State the actual total duration of the video in seconds.

**Output Format:**

The final output MUST be a single, valid JSON object adhering strictly to the following structure. Ensure all string values are properly escaped within the JSON.

{EXAMPLE_JSON_STRUCTURE}

**Final Checklist for the AI:**
*   Have I identified subtle background and ambient sounds?
*   Are my timestamps precise and granular for all events?
*   Is the `description` for VoiceOver *only* the spoken text?
*   Are SFX/Music descriptions detailed yet concise (under 450 chars)?
*   Is the JSON structure perfectly valid?

Strive for a complete and accurate audio map. Your detailed analysis is critical.
"""

def analyze_video_with_gemini(api_key: str, video_path_str: str, output_json_path_str: str):
    if not api_key:
        print("ERROR: The GOOGLE_API_KEY is required.")
        return

    genai.configure(api_key=api_key)

    video_file_path = Path(video_path_str)
    if not video_file_path.is_file():
        print(f"ERROR: Video file not found at '{video_file_path}'. Please check the path.")
        return

    print(f"Attempting to process video: {video_file_path}")
    print(f"Using Gemini model: {MODEL_NAME}")
    print("This may take a significant amount of time depending on video length and API load...")

    uploaded_file = None # To keep track of the file for potential deletion
    try:
        # 1. Upload the video file using the Gemini File API
        print(f"Uploading '{video_file_path.name}' to Gemini... This can take a while.")
        # Providing a display name is optional but can be helpful for management.
        uploaded_file = genai.upload_file(path=video_file_path, display_name=video_file_path.name)
        print(f"File uploaded: '{uploaded_file.display_name}' (Name: {uploaded_file.name}, URI: {uploaded_file.uri})")
        print(f"Current state: {uploaded_file.state.name}")

        # 2. Wait for the file to be processed by Gemini and become ACTIVE
        while uploaded_file.state.name == "PROCESSING":
            print("Video is processing... waiting 10 seconds.")
            time.sleep(10)
            uploaded_file = genai.get_file(name=uploaded_file.name) # Refresh file state
            print(f"Current state: {uploaded_file.state.name}")

        if uploaded_file.state.name == "FAILED":
            print(f"ERROR: Video processing failed. URI: {uploaded_file.uri}")
            # Consider genai.delete_file(name=uploaded_file.name) here if you want to clean up failed uploads
            return
        
        if uploaded_file.state.name != "ACTIVE":
            print(f"ERROR: Video file is not active. Current state: {uploaded_file.state.name}. URI: {uploaded_file.uri}")
            return
            
        print("Video processed and active. Generating content with Gemini...")

        # 3. Generate content using the model
        model = genai.GenerativeModel(MODEL_NAME)
        
        # Pass the uploaded file object directly in the prompt list
        response = model.generate_content([PROMPT_TEXT, uploaded_file])

        # 4. Process the response
        if not response.candidates:
            print("ERROR: No content generated by Gemini. The response might be empty or blocked.")
            if hasattr(response, 'prompt_feedback') and response.prompt_feedback:
                print(f"Prompt Feedback: {response.prompt_feedback}")
            return

        generated_text = response.text
        print("\n--- Gemini Raw Response ---")
        print(generated_text)
        print("--- End of Gemini Raw Response ---\n")

        # 5. Attempt to parse the JSON and save it
        try:
            # Clean the response: Gemini might wrap the JSON in markdown (```json ... ```)
            cleaned_text = generated_text.strip()
            if cleaned_text.startswith("```json"):
                cleaned_text = cleaned_text[7:-3].strip()
            elif cleaned_text.startswith("```"): # More generic markdown block
                 cleaned_text = cleaned_text[3:-3].strip()

            parsed_json = json.loads(cleaned_text)
            
            with open(output_json_path_str, 'w') as f:
                json.dump(parsed_json, f, indent=2)
            print(f"Successfully analyzed video and saved results to '{output_json_path_str}'")

        except json.JSONDecodeError as e:
            print(f"ERROR: Failed to decode JSON from Gemini's response: {e}")
            print("The raw response from Gemini was (also saved to .txt file):")
            print(generated_text)
            error_txt_file = f"{output_json_path_str}.error.txt"
            with open(error_txt_file, 'w') as f_err:
                f_err.write(generated_text)
            print(f"Raw response saved to '{error_txt_file}' for inspection.")
        except Exception as e:
            print(f"An unexpected error occurred while processing Gemini's response: {e}")
            print("The raw response was:")
            print(generated_text)

    except Exception as e:
        print(f"An ERROR occurred: {e}")
        if "API_KEY_INVALID" in str(e) or "API key not valid" in str(e):
             print("Please ensure your GOOGLE_API_KEY is correct and has the necessary permissions.")
        elif "Quota" in str(e).lower() or "resource_exhausted" in str(e).lower():
            print("You might have exceeded your API quota or rate limits. Please check your Google Cloud Console.")
        elif "permission_denied" in str(e).lower():
            print("Permission denied. Ensure your API key has permissions for the Gemini API and the File Service.")

    finally:
        # 6. Clean up the uploaded file (optional, but good practice to avoid storage costs)
        if uploaded_file:
            try:
                print(f"Attempting to delete uploaded file: {uploaded_file.name}")
                genai.delete_file(name=uploaded_file.name)
                print(f"Successfully deleted file: {uploaded_file.name}")
            except Exception as e:
                print(f"Could not delete uploaded file {uploaded_file.name}: {e}")
                print("You may need to delete it manually from the Google Cloud Console or via the API.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Analyze video with Gemini")
    parser.add_argument("--api-key", required=True, help="Google API key")
    parser.add_argument("--video-path", default=VIDEO_FILE_PATH_STR, help="Path to the video file")
    parser.add_argument("--output-json", default=OUTPUT_JSON_PATH_STR, help="Path to the output JSON file")
    args = parser.parse_args()

    analyze_video_with_gemini(args.api_key, args.video_path, args.output_json)
