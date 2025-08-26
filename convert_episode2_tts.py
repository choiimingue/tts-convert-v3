"""
Convert the_return_ep2.txt to TTS using ElevenLabs V3 API
"""

import os
import requests
import time
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class EpisodeTTSConverter:
    def __init__(self):
        self.api_key = os.getenv("ELEVENLABS_API_KEY")
        if not self.api_key:
            raise ValueError("ELEVENLABS_API_KEY not found in .env file")
        
        self.base_url = "https://api.elevenlabs.io/v1"
        self.headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json"
        }
        self.voice_id = "w30mOFA2YdoRarWOac3l"
        self.model_id = "eleven_v3"  # V3 Alpha model for emotional expressiveness
        
    def generate_tts(self, text: str, output_file: str, paragraph_num: int):
        """Generate TTS for a single paragraph"""
        endpoint = f"{self.base_url}/text-to-speech/{self.voice_id}"
        
        # V3 best practice: ensure text is substantial for better consistency
        if len(text.strip()) < 10:
            print(f"  Skipping paragraph {paragraph_num}: too short")
            return None
        
        payload = {
            "text": text,
            "model_id": self.model_id,
            "voice_settings": {
                "stability": 0.5,  # V3 recommendation: balanced for emotional range
                "similarity_boost": 0.75,
                "style": 0.6,  # V3 allows more expressive emotional delivery
                "use_speaker_boost": True
            }
        }
        
        print(f"  Generating audio for paragraph {paragraph_num}...")
        print(f"    Text preview: {text[:50]}...")
        
        try:
            response = requests.post(
                endpoint,
                headers=self.headers,
                json=payload,
                timeout=60  # Increased timeout for V3 model
            )
            if response.status_code == 200:
                with open(output_file, "wb") as f:
                    f.write(response.content)
                print(f"    ✓ Saved to: {output_file}")
                return output_file
            else:
                print(f"    ✗ Error {response.status_code}: {response.text}")
                return None
                
        except requests.exceptions.Timeout:
            print(f"    ✗ Request timeout for paragraph {paragraph_num}")
            return None
        except Exception as e:
            print(f"    ✗ Error: {e}")
            return None
    
    def process_episode(self, input_file: str, output_dir: str):
        """Process entire episode file"""
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # Read the episode text
        with open(input_file, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Split into paragraphs (non-empty lines)
        paragraphs = [p.strip() for p in content.split("\n") if p.strip()]
        
        print(f"Found {len(paragraphs)} paragraphs to process")
        print("=" * 50)
        
        audio_files = []
        failed_paragraphs = []
        
        for i, paragraph in enumerate(paragraphs, 1):
            output_file = output_path / f"paragraph_{i:03d}.mp3"
            
            # Generate TTS
            result = self.generate_tts(paragraph, str(output_file), i)
            
            if result:
                audio_files.append(result)
            else:
                failed_paragraphs.append(i)
            
            # Rate limiting (avoid hitting API limits)
            # V3 model needs more time between requests
            if i < len(paragraphs):
                time.sleep(2)  # 2 second delay for V3 model
        
        print("=" * 50)
        print(f"Processing complete!")
        print(f"  Successfully generated: {len(audio_files)} files")
        
        if failed_paragraphs:
            print(f"  Failed paragraphs: {failed_paragraphs}")
        
        # Create a combined audio using ffmpeg if available
        if audio_files and len(audio_files) > 1:
            self.combine_audio_files(audio_files, output_path / "episode2_complete.mp3")
        
        return audio_files
    
    def combine_audio_files(self, file_paths: list, output_file: Path):
        """Combine multiple audio files into one using ffmpeg"""
        import subprocess
        
        # Create concat list file
        list_file = output_file.parent / "concat_list.txt"
        
        try:
            with open(list_file, "w") as f:
                for path in file_paths:
                    # Use absolute paths for ffmpeg
                    abs_path = Path(path).absolute()
                    f.write(f"file '{abs_path}'\n")
            
            print("\nCombining audio files...")
            
            cmd = [
                "ffmpeg", "-f", "concat", "-safe", "0",
                "-i", str(list_file), 
                "-c", "copy", 
                str(output_file), 
                "-y",
                "-loglevel", "error"
            ]
            
            subprocess.run(cmd, check=True)
            print(f"✓ Combined audio saved to: {output_file}")
            
            # Clean up list file
            list_file.unlink()
            
        except subprocess.CalledProcessError as e:
            print(f"✗ Error combining audio files: {e}")
        except FileNotFoundError:
            print("ℹ ffmpeg not found. Install ffmpeg to combine audio files automatically.")
            print(f"  Individual paragraph files are saved in: {output_file.parent}")


def main():
    print("ElevenLabs TTS Converter for Episode 2")
    print("=" * 50)
    
    # Initialize converter
    try:
        converter = EpisodeTTSConverter()
        print(f"✓ API key loaded from .env")
        print(f"✓ Using voice ID: {converter.voice_id}")
        print("=" * 50)
    except ValueError as e:
        print(f"✗ Error: {e}")
        print("Please ensure ELEVENLABS_API_KEY is set in your .env file")
        return
    
    # Process the episode
    input_file = "the_return_ep2.txt"
    output_dir = "episode2_audio"
    
    if not Path(input_file).exists():
        print(f"✗ Error: {input_file} not found")
        return
    
    print(f"Processing: {input_file}")
    print(f"Output directory: {output_dir}")
    print("=" * 50)
    
    # Start processing
    audio_files = converter.process_episode(input_file, output_dir)
    
    if audio_files:
        print("\n✓ TTS conversion completed successfully!")
        print(f"  Audio files saved in: {output_dir}/")
        if Path(f"{output_dir}/episode2_complete.mp3").exists():
            print(f"  Complete episode: {output_dir}/episode2_complete.mp3")
    else:
        print("\n✗ TTS conversion failed")


if __name__ == "__main__":
    main()