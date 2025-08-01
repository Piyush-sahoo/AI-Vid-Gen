import os
import json
from pathlib import Path
import argparse
from elevenlabs.client import ElevenLabs
from elevenlabs import play, save

# --- Configuration ---
# Assuming output.json is in the same directory and contains the SFX descriptions
INPUT_JSON_PATH = "output.json"
OUTPUT_SFX_DIR = "elevenlabs_output_sfx"

def generate_sfx_with_elevenlabs(api_key: str, input_json_path_str: str, output_dir_str: str):
    if not api_key:
        print("ERROR: The ELEVENLABS_API_KEY is required.")
        return

    try:
        client = ElevenLabs(api_key=api_key)
        print("Successfully connected to ElevenLabs API.")
    except Exception as e:
        print(f"Error initializing ElevenLabs client: {e}")
        return

    input_json_file = Path(input_json_path_str)
    if not input_json_file.is_file():
        print(f"ERROR: Input JSON file not found at '{input_json_file}'.")
        return

    output_sfx_path = Path(output_dir_str)
    if not output_sfx_path.exists():
        output_sfx_path.mkdir(parents=True, exist_ok=True)
        print(f"Created output directory: {output_sfx_path}")

    try:
        with open(input_json_file, 'r') as f:
            data = json.load(f)
    except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from {input_json_file}")
        return
    except Exception as e:
        print(f"Error reading {input_json_file}: {e}")
        return

    audio_elements = data.get("audio_elements", [])
    if not audio_elements:
        print(f"No 'audio_elements' found in {input_json_file}.")
        return

    print(f"\nFound {len(audio_elements)} audio elements to process from {input_json_file}.")

    for i, element in enumerate(audio_elements):
        element_id = element.get("id", f"sfx_item_{i+1}")
        description = element.get("description")
        element_type = element.get("type", "").upper()
        start_time = element.get("start_time")
        end_time = element.get("end_time")

        # element_type is already uppercased from: element_type = element.get("type", "").upper()

        if element_type not in ["SFX", "VOICEOVER"]:
            print(f"Skipping '{element_id}' (type: {element_type}). Only processing 'SFX' or 'VOICEOVER' elements.")
            continue

        if not description:
            print(f"Skipping '{element_id}' (type: {element_type}) due to missing description.")
            continue
        
        audio_data_to_save = None # Renamed to avoid conflict if original audio_data was used elsewhere
        print_prefix = ""
        generation_successful = False

        if element_type == "SFX":
            print_prefix = "SFX"
            target_duration_seconds = None
            if isinstance(start_time, (int, float)) and isinstance(end_time, (int, float)) and end_time > start_time:
                target_duration_seconds = round(end_time - start_time, 2)
            
            prompt_text_sfx = description
            if target_duration_seconds:
                prompt_text_sfx += f" (The sound effect should be approximately {target_duration_seconds} seconds long)."
                print(f"\nProcessing SFX: {element_id} (Target duration: {target_duration_seconds}s)")
            else:
                print(f"\nProcessing SFX: {element_id} (Target duration: Not specified)")
            
            print(f"Prompt for ElevenLabs SFX: \"{prompt_text_sfx}\"")
            print("Generating SFX with ElevenLabs... This may take a moment.")
            try:
                generated_sfx_data = client.text_to_sound_effects.convert(
                    text=prompt_text_sfx,
                )
                if generated_sfx_data:
                    audio_data_to_save = generated_sfx_data
                    generation_successful = True
                else:
                    print(f"ERROR: ElevenLabs SFX generation returned no data for '{element_id}'.")
            except Exception as e:
                print(f"ERROR during ElevenLabs SFX generation for '{element_id}': {e}")
                if "free tier" in str(e).lower() or "quota" in str(e).lower():
                    print("You might have exceeded your ElevenLabs API quota or free tier limits.")

        elif element_type == "VOICEOVER":
            print_prefix = "VoiceOver"
            print(f"\nProcessing VoiceOver: {element_id}")
            # For VoiceOver, the description is the direct text to be spoken.
            print(f"Text for ElevenLabs TTS: \"{description}\"")
            
            # Configuration for TTS - these can be made configurable if needed
            default_voice_id = "21m00Tcm4TlvDq8ikWAM"  # Example: Rachel's voice ID
            default_model_id = "eleven_multilingual_v2" # A common TTS model, e.g., eleven_multilingual_v2

            print(f"Generating VoiceOver with ElevenLabs (Voice ID: {default_voice_id}, Model: {default_model_id})... This may take a moment.")
            try:
                generated_tts_data = client.text_to_speech.convert(
                    voice_id=default_voice_id,
                    text=description, # Use the original description directly for TTS
                    model_id=default_model_id,
                    # Optional parameters for TTS if needed:
                    # optimize_streaming_latency="0", 
                    # output_format="mp3_44100_128",
                    # voice_settings=VoiceSettings(stability=0.7, similarity_boost=0.75) # Requires importing VoiceSettings
                )
                if generated_tts_data:
                    audio_data_to_save = generated_tts_data
                    generation_successful = True
                else:
                    print(f"ERROR: ElevenLabs TTS generation returned no data for '{element_id}'.")
            except Exception as e:
                print(f"ERROR during ElevenLabs TTS generation for '{element_id}': {e}")
                if "free tier" in str(e).lower() or "quota" in str(e).lower():
                    print("You might have exceeded your ElevenLabs API quota or free tier limits.")

        # Common saving logic for both SFX and VoiceOver
        if generation_successful and audio_data_to_save:
            file_name = f"{element_id}.mp3" # Ensure element_id is filename-friendly
            full_save_path = output_sfx_path / file_name
            try:
                save(audio=audio_data_to_save, filename=str(full_save_path))
                print(f"Successfully generated and saved {print_prefix} to: {full_save_path}")
            except Exception as e:
                print(f"ERROR saving {print_prefix} audio for '{element_id}' to '{full_save_path}': {e}")
        elif element_type in ["SFX", "VOICEOVER"] and not generation_successful:
            # This case is when API call failed (exception caught) or returned no data (explicitly checked).
            # Specific error messages would have been printed within the try-except blocks or the if-else for data check.
            # No additional generic message needed here unless desired.
            pass

    print("\nElevenLabs SFX generation pipeline finished.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate SFX with ElevenLabs")
    parser.add_argument("--api-key", required=True, help="ElevenLabs API key")
    parser.add_argument("--input-json", default=INPUT_JSON_PATH, help="Path to the input JSON file")
    parser.add_argument("--output-dir", default=OUTPUT_SFX_DIR, help="Path to the output directory")
    args = parser.parse_args()

    generate_sfx_with_elevenlabs(args.api_key, args.input_json, args.output_dir)
