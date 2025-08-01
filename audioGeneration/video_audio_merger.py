import os
import ffmpeg

def merge_video_and_audio(video_path, audio_path, output_path):
    print(f"🎬 Merging:\n   📹 Video: {video_path}\n   🔈 Audio: {audio_path}")

    if not os.path.exists(video_path) or not os.path.exists(audio_path):
        print("❌ One or both input files do not exist.")
        return

    try:
        video_stream = ffmpeg.input(video_path)
        audio_stream = ffmpeg.input(audio_path)

        (
            ffmpeg
            .output(video_stream, audio_stream, output_path,
                    vcodec='copy',
                    acodec='aac',
                    shortest=None)
            .overwrite_output()
            .run()
        )
        print(f"✅ Output saved to: {output_path}")

    except ffmpeg.Error as e:
        print("❌ FFmpeg error:")
        print(e.stderr.decode() if e.stderr else "No stderr.")
    except Exception as e:
        print("❌ Unexpected error:", e)


if __name__ == "__main__":
    VIDEO_FILENAME = "blue_porche.mp4"
    AUDIO_FILENAME = "final_merged_audio.mp3"
    OUTPUT_FILENAME = "final_video_with_audio.mp4"

    current_dir = os.path.dirname(os.path.abspath(__file__))

    video_file_path = os.path.join(current_dir, VIDEO_FILENAME)
    audio_file_path = os.path.join(current_dir, AUDIO_FILENAME)
    output_file_path = os.path.join(current_dir, OUTPUT_FILENAME)

    print(f"📁 Script directory: {current_dir}")
    print(f"🎥 Video input: {video_file_path}")
    print(f"🔊 Audio input: {audio_file_path}")
    print(f"📽️ Output video: {output_file_path}")

    merge_video_and_audio(video_file_path, audio_file_path, output_file_path)
