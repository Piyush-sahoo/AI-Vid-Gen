import json
import os
import torch
from audiocraft.models import AudioGen
from audiocraft.data.audio import audio_write

def generate_audio_pipeline(input_json_path="output.json", output_dir="output"):
    """
    Generates audio segments based on descriptions in a JSON file using AudioGen.

    Args:
        input_json_path (str): Path to the input JSON file.
        output_dir (str): Directory to save the generated audio files.
    """
    try:
        with open(input_json_path, 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Error: Input file not found at {input_json_path}")
        return
    except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from {input_json_path}")
        return

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created output directory: {output_dir}")

    # Load the AudioGen model
    # Using a medium-sized model. Other options: 'facebook/audiogen-small', 'facebook/audiogen-large'
    # Ensure you have the model downloaded or it will download on first run.
    print("Loading AudioGen model (facebook/audiogen-medium)... This might take a while.")
    try:
        model = AudioGen.get_pretrained('facebook/audiogen-medium')
        # Set the generation parameters
        # duration can be adjusted as needed, but longer durations take more time and memory
        # The descriptions in the JSON have start_time and end_time,
        # implying specific durations. We'll use a fixed duration for generation
        # for simplicity here, as Audiogen generates based on prompt, not strict timing.
        # The user can later trim/adjust these segments.
        # A common generation duration is 5-10 seconds. Let's use 5 for now.
        model.set_generation_params(duration=5) # Generate 5-second audio clips
        print("AudioGen model loaded successfully.")
    except Exception as e:
        print(f"Error loading AudioGen model: {e}")
        print("Please ensure Audiocraft is installed correctly and you have an internet connection for model download if it's the first time.")
        return

    audio_elements = data.get("audio_elements", [])

    if not audio_elements:
        print("No audio elements found in the input JSON.")
        return

    print(f"\nFound {len(audio_elements)} audio elements to process.")

    for i, element in enumerate(audio_elements):
        description = element.get("description")
        element_id = element.get("id", f"unknown_id_{i+1}")
        element_type = element.get("type", "SFX") # Default to SFX if type is missing

        if not description:
            print(f"Skipping element '{element_id}' due to missing description.")
            continue

        # We will only generate for 'SFX' and 'VoiceOver' types for now, as 'Music' type
        # might be better handled by MusicGen if available and configured.
        # The user specifically asked for "audio/sound effect generation pipeline".
        # If they want music too, they can specify or we can adjust.
        if element_type not in ["SFX", "VoiceOver"]:
            print(f"Skipping element '{element_id}' (type: {element_type}). Currently only processing SFX and VoiceOver.")
            continue

        print(f"\nProcessing element: {element_id} ({element_type})")
        print(f"Description: {description}")

        try:
            # Generate audio
            # Audiocraft can take a list of descriptions
            print("Generating audio...")
            wav = model.generate([description])  # wav is a Tensor [batch_size, channels, samples]

            if wav is None or wav.nelement() == 0:
                print(f"Audio generation failed for '{element_id}'. No audio data produced.")
                continue

            # Save the audio
            # audio_write expects a path prefix, it will append '.wav'
            # It also expects the audio tensor to be [channels, samples] for a single file,
            # so we take the first item from the batch.
            output_filename_prefix = os.path.join(output_dir, str(element_id))
            
            # Ensure the tensor is on CPU and is 2D [channels, samples]
            audio_sample_for_saving = wav[0].cpu()

            audio_write(
                output_filename_prefix,
                audio_sample_for_saving,
                model.sample_rate,
                strategy="loudness", # Normalizes audio
                loudness_compressor=True
            )
            print(f"Successfully generated and saved: {output_filename_prefix}.wav")

        except RuntimeError as e:
            if "CUDA out of memory" in str(e):
                print(f"CUDA out of memory for element '{element_id}'. Try reducing batch size (if applicable), model size, or duration.")
                print("You might need a GPU with more VRAM or try running on CPU (which will be much slower).")
            else:
                print(f"An error occurred during audio generation or saving for '{element_id}': {e}")
        except Exception as e:
            print(f"An unexpected error occurred for element '{element_id}': {e}")

    print("\nAudio generation pipeline finished.")

if __name__ == "__main__":
    # Before running, ensure you have PyTorch and Audiocraft installed.
    # pip install torch torchaudio
    # pip install audiocraft
    #
    # Also, make sure 'input.json' is in the same directory as this script,
    # or provide the correct path.
    generate_audio_pipeline()
