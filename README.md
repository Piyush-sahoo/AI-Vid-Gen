# Veo 2 Video Generator

A Python script to generate high-quality videos using Google's Veo 2 model through the Gemini API. This script supports both text-to-video and image-to-video generation with customizable parameters.

## Features

- **Text-to-Video Generation**: Create videos from detailed text prompts
- **Image-to-Video Generation**: Animate static images with optional text prompts
- **Customizable Parameters**: Control aspect ratio, duration, person generation, and more
- **Negative Prompts**: Specify what you don't want in your videos
- **Batch Generation**: Generate up to 2 videos per request
- **Command Line Interface**: Easy-to-use CLI with comprehensive options

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

2. Make sure you have Python 3.7+ installed.

## API Key

The script uses the hardcoded API key: 

You can also provide your own API key using the `--api-key` parameter.

## Usage

### Text-to-Video Generation

Generate a video from a text prompt:

```bash
python veo2_video_generator.py --mode text --prompt "Cinematic aerial shot of a red sailboat on a turquoise ocean at golden sunset, gentle waves, peaceful atmosphere"
```

With additional parameters:
```bash
python veo2_video_generator.py \
    --mode text \
    --prompt "A majestic snow leopard walking through a winter forest, cinematic style" \
    --aspect-ratio "16:9" \
    --duration 7 \
    --num-videos 2 \
    --negative-prompt "people, text, logos, artificial structures"
```

### Image-to-Video Generation

Animate an existing image:

```bash
python veo2_video_generator.py \
    --mode image \
    --image "path/to/your/image.jpg" \
    --prompt "Gentle breeze making leaves rustle and flowers sway naturally" \
    --duration 6
```

### Parameters

| Parameter | Description | Options | Default |
|-----------|-------------|---------|---------|
| `--mode` | Generation mode | `text`, `image` | Required |
| `--prompt` | Text description for video | Any descriptive text | Required |
| `--image` | Path to input image | Valid image file path | Required for image mode |
| `--aspect-ratio` | Video aspect ratio | `16:9`, `9:16` | `16:9` |
| `--duration` | Video length in seconds | 5-8 | 6 |
| `--person-generation` | Person generation policy | `dont_allow`, `allow_adult`, `allow_all` | `dont_allow` |
| `--num-videos` | Number of videos to generate | 1, 2 | 1 |
| `--negative-prompt` | What to avoid (text mode only) | Any descriptive text | None |
| `--api-key` | Gemini API key | Valid API key | Hardcoded default |

## Example Usage in Code

### Simple Text-to-Video

```python
from veo2_video_generator import Veo2VideoGenerator

# Initialize generator
generator = Veo2VideoGenerator()

# Generate video from text
videos = generator.generate_text_to_video(
    prompt="A peaceful mountain lake reflecting the sky at sunrise, cinematic camera movement",
    aspect_ratio="16:9",
    duration_seconds=7
)

print(f"Generated videos: {videos}")
```

### Image-to-Video with Custom Prompt

```python
# Animate an image
videos = generator.generate_image_to_video(
    image_path="landscape.jpg",
    prompt="Clouds moving slowly across the sky, gentle water ripples",
    duration_seconds=6
)
```

## Prompt Engineering Tips

For best results with Veo 2, include these elements in your prompts:

### Text-to-Video Prompts

1. **Camera Movement**: "aerial shot", "tracking shot", "dolly zoom", "panning"
2. **Visual Style**: "cinematic", "documentary", "film noir", "vintage"
3. **Lighting**: "golden hour", "soft lighting", "dramatic shadows"
4. **Atmosphere**: "peaceful", "energetic", "mysterious", "romantic"
5. **Technical Details**: "shallow depth of field", "4K quality", "smooth motion"

### Example Good Prompts

**Nature Scene:**
```
"Cinematic aerial shot of a majestic waterfall cascading down moss-covered rocks in a lush tropical rainforest. Golden sunlight filters through the canopy, creating dappled light on the water. Gentle mist rises from the pool below. The camera slowly pulls back to reveal the full height of the waterfall."
```

**Urban Scene:**
```
"Smooth tracking shot following a vintage red convertible driving through neon-lit city streets at night. Rain reflects the colorful lights on the wet asphalt. The camera maintains a low angle, capturing the car's movement and the urban atmosphere. Film noir style, dramatic lighting."
```

**Product Showcase:**
```
"Close-up product shot of a luxury perfume bottle on marble surface. Soft, diffused lighting creates elegant shadows. A single drop of perfume slowly rolls down the side of the bottle. Shallow depth of field, premium aesthetic, commercial photography style."
```

## Video Specifications

- **Resolution**: 720p (1280x720)
- **Frame Rate**: 24fps
- **Duration**: 5-8 seconds (variable)
- **Aspect Ratios**: 16:9 (landscape) or 9:16 (portrait)
- **Format**: MP4
- **Latency**: 2-6 minutes per video

## Notes

1. **Paid Feature**: Veo 2 is a paid feature and requires a valid billing account
2. **Storage**: Generated videos are stored on Google's servers for 2 days
3. **Watermarking**: Videos are watermarked with SynthID for AI content identification
4. **Safety Filters**: Content is filtered for safety and copyright compliance
5. **Regional Restrictions**: Some features may not be available in all regions

## Troubleshooting

### Common Issues

1. **"Rate limit exceeded"**: Wait and retry, or reduce the number of concurrent requests
2. **"Model currently unavailable"**: High demand, try again later
3. **Poor video quality**: Improve your prompts with more specific details
4. **File not found**: Ensure image paths are correct for image-to-video mode

### Error Handling

The script includes comprehensive error handling and will display helpful messages for common issues.

## License

This project is for educational and development purposes. Please respect Google's Terms of Service when using the Gemini API.

## Contributing

Feel free to submit issues and enhancement requests! 