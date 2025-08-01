import os
import json
from pathlib import Path
from pydub import AudioSegment
from pydub.utils import mediainfo

# --- Configuration ---
# Assuming output.json is in the same directory
INPUT_JSON_PATH = "output.json"
# Directory where ElevenLabs generated SFX are stored
SFX_SOURCE_DIR = "elevenlabs_output_sfx"
# Name for the final merged audio file
FINAL_OUTPUT_FILENAME = "final_merged_audio.mp3"
# Output format
OUTPUT_FORMAT = "mp3"
# Fade duration in milliseconds for smoothing SFX edges
FADE_DURATION_MS = 20 # e.g., 20ms for a quick fade to remove clicks

def merge_sfx_to_timeline(input_json_path_str: str, sfx_dir_str: str, final_output_name: str):
    input_json_file = Path(input_json_path_str)
    sfx_source_path = Path(sfx_dir_str)
    
    if not input_json_file.is_file():
        print(f"ERROR: Input JSON file not found at '{input_json_file}'.")
        return
    
    if not sfx_source_path.is_dir():
        print(f"ERROR: SFX source directory not found at '{sfx_source_path}'.")
        return

    try:
        with open(input_json_file, 'r') as f:
            data = json.load(f)
    except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from {input_json_file}")
        return
    except Exception as e:
        print(f"Error reading {input_json_file}: {e}")
        return

    video_duration_seconds = data.get("video_duration_seconds")
    audio_elements = data.get("audio_elements", [])

    if not audio_elements:
        print(f"No 'audio_elements' found in {input_json_file}.")
        # If there are no elements, we could create an empty audio file of video_duration_seconds
        # or just exit. For now, let's exit if no elements.
        if video_duration_seconds:
            print(f"Consider creating a silent track of {video_duration_seconds}s if intended.")
        return

    if not video_duration_seconds:
        # Calculate total duration from the last audio element's end time if not specified
        max_end_time = 0
        for element in audio_elements:
            if element.get("end_time") and element["end_time"] > max_end_time:
                max_end_time = element["end_time"]
        if max_end_time == 0:
            print("ERROR: 'video_duration_seconds' is not specified in JSON and cannot be inferred from audio elements.")
            return
        video_duration_seconds = max_end_time
        print(f"Warning: 'video_duration_seconds' not found. Inferred total duration: {video_duration_seconds}s")

    total_duration_ms = int(video_duration_seconds * 1000)
    final_track = AudioSegment.silent(duration=total_duration_ms)
    print(f"Created a silent base track of {video_duration_seconds} seconds.")

    # Sort elements by start time to handle potential overlaps more predictably if any
    # Though with overlay, order of processing for non-overlapping segments doesn't strictly matter.
    # But it's good practice.
    audio_elements.sort(key=lambda x: x.get("start_time", 0))

    for i, element in enumerate(audio_elements):
        element_id = element.get("id")
        element_type = element.get("type", "").upper()
        start_time_sec = element.get("start_time")
        end_time_sec = element.get("end_time") # This defines the slot duration

        if element_type not in ["SFX", "VOICEOVER"]:
            print(f"Skipping '{element_id}' (type: {element_type}). Only processing 'SFX' or 'VOICEOVER' elements for merging.")
            continue

        if element_id is None or start_time_sec is None or end_time_sec is None:
            print(f"Skipping element due to missing id, start_time, or end_time: {element}")
            continue
        
        sfx_filename = f"{element_id}.mp3" # Assuming all SFX are mp3
        sfx_file_path = sfx_source_path / sfx_filename

        if not sfx_file_path.is_file():
            print(f"Warning: Audio file not found for '{element_id}' (type: {element_type}) at '{sfx_file_path}'. Skipping.")
            continue

        print(f"\nProcessing {element_type}: {element_id}")
        print(f"  File: {sfx_file_path}")
        print(f"  Target slot: {start_time_sec:.2f}s - {end_time_sec:.2f}s")

        try:
            sfx_segment = AudioSegment.from_file(sfx_file_path, format="mp3")
            
            # Calculate the duration of the slot for this audio element
            slot_duration_ms = int((end_time_sec - start_time_sec) * 1000)
            if slot_duration_ms <= 0:
                print(f"Warning: Element '{element_id}' (type: {element_type}) has zero or negative slot duration. Skipping.")
                continue

            # Adjust audio segment to fit the slot: truncate if longer, it will be shorter if naturally so.
            # Pydub slices are in milliseconds.
            actual_audio_duration_ms = len(sfx_segment)
            
            # Determine the segment to work with (original or truncated)
            if actual_audio_duration_ms > slot_duration_ms:
                processed_audio_segment = sfx_segment[:slot_duration_ms]
                print(f"  Audio (type: {element_type}) truncated from {actual_audio_duration_ms/1000:.2f}s to fit slot duration {slot_duration_ms/1000:.2f}s.")
            else:
                processed_audio_segment = sfx_segment
                if actual_audio_duration_ms < slot_duration_ms:
                     print(f"  Audio (type: {element_type}) is shorter ({actual_audio_duration_ms/1000:.2f}s) than slot ({slot_duration_ms/1000:.2f}s). Silence will fill the remainder of the slot.")

            # Apply fade-in and fade-out for smoothing, ensuring fade duration isn't too long for the clip
            current_segment_len_ms = len(processed_audio_segment)
            actual_fade_duration = min(FADE_DURATION_MS, current_segment_len_ms // 2) # Ensure fade is not more than half the clip

            if actual_fade_duration > 0:
                audio_segment_to_overlay = processed_audio_segment.fade_in(actual_fade_duration).fade_out(actual_fade_duration)
                print(f"  Applied {actual_fade_duration}ms fade-in and fade-out.")
            else:
                audio_segment_to_overlay = processed_audio_segment # Too short to fade

            start_time_ms = int(start_time_sec * 1000)
            
            # Overlay the (potentially truncated and faded) audio element onto the final track
            final_track = final_track.overlay(audio_segment_to_overlay, position=start_time_ms)
            print(f"  Overlayed '{element_id}' (type: {element_type}) at {start_time_ms / 1000:.2f}s.")

        except Exception as e:
            print(f"Error processing or overlaying audio element '{element_id}' (type: {element_type}): {e}")
            # Attempt to get more info if it's a pydub/ffmpeg issue
            try:
                info = mediainfo(str(sfx_file_path))
                print(f"  Media info for {sfx_file_path}: {info}")
            except Exception as ie:
                print(f"  Could not get media info for {sfx_file_path}: {ie}")
            print("  Ensure FFmpeg is installed and accessible by pydub if you see format errors.")


    # Export the final audio
    try:
        final_output_path = Path(final_output_name)
        print(f"\nExporting final merged audio to '{final_output_path}' as {OUTPUT_FORMAT}...")
        final_track.export(str(final_output_path), format=OUTPUT_FORMAT)
        print("Successfully exported final audio track.")
    except Exception as e:
        print(f"Error exporting final audio: {e}")
        print("Ensure FFmpeg is installed and accessible by pydub for MP3 export.")

if __name__ == "__main__":
    # Ensure pydub is installed (pip install pydub)
    # Ensure FFmpeg is installed and in PATH for mp3 support
    # Ensure output.json and the elevenlabs_output_sfx directory exist and are populated.
    merge_sfx_to_timeline(INPUT_JSON_PATH, SFX_SOURCE_DIR, FINAL_OUTPUT_FILENAME)
