"""
Convert their_second_kiss.txt to TTS with audio tags using ElevenLabs V3
"""

import os
import requests
import time
import re
from pathlib import Path
from dotenv import load_dotenv
from typing import List, Tuple

# Load environment variables
load_dotenv()

class EmotionalTTSConverter:
    def __init__(self):
        self.api_key = os.getenv("ELEVENLABS_API_KEY")
        if not self.api_key:
            raise ValueError("ELEVENLABS_API_KEY not found in .env file")
        
        self.base_url = "https://api.elevenlabs.io/v1"
        self.headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json"
        }
        self.voice_id = "vAK5DVufAHeCWJQcBFre"  # Specified voice ID
        self.model_id = "eleven_v3"  # V3 model for audio tags support
        
    def analyze_and_tag_text(self, text: str, line_num: int) -> str:
        """
        Analyze text and add appropriate audio tags based on emotional context
        """
        # Dialogue detection patterns
        is_dialogue = '"' in text or '?' in text or '!' in text
        
        # Emotional context analysis
        tagged_text = text
        
        # Line-specific tagging based on content analysis
        if line_num == 1:
            # Narration about hard work - neutral tone
            tagged_text = text
        elif line_num in [2, 3]:
            # Description of work life - matter-of-fact
            tagged_text = text
        elif line_num == 4:
            # Doubt/suspicion
            tagged_text = "[curious] " + text
        elif line_num == 7:
            # Friendly greeting with smile
            tagged_text = text.replace('"', '"[friendly] ', 1)
        elif line_num == 8:
            # Casual response
            tagged_text = text.replace('"아니요', '"[casual] 아니요', 1)
        elif line_num == 9:
            # Curious question
            tagged_text = text.replace('"네."', '"[agreeable] 네."', 1)
            tagged_text = tagged_text.replace('"그런데', '"[curious] 그런데', 1)
        elif line_num == 10:
            # Awkward laugh
            tagged_text = text.replace('"미리미리', '"[laughs nervously] 미리미리', 1)
        elif line_num == 20:
            # Suspicious questioning
            tagged_text = text.replace('"야 서희야', '"[suspicious] 야 서희야', 1)
        elif line_num == 24:
            # Surprised voice
            tagged_text = text.replace('"소영 선생님', '"[surprised] 소영 선생님', 1)
        elif line_num == 25:
            # Hurried response
            tagged_text = text.replace('"아, 아니에요', '"[nervous] 아, 아니에요', 1)
        elif line_num == 30:
            # Direct confrontation
            tagged_text = text.replace('"소영 선생님', '"[assertive] 소영 선생님', 1)
        elif line_num == 32:
            # Awkward denial
            tagged_text = text.replace('"아무것도', '"[defensive] 아무것도', 1)
        elif line_num == 34:
            # Suspicious inquiry
            tagged_text = text.replace('"또 다른', '"[suspicious] 또 다른', 1)
        elif line_num == 35:
            # Flustered response
            tagged_text = text.replace('"없어요!', '"[flustered] 없어요!', 1)
        elif line_num == 39:
            # Dejected response
            tagged_text = text.replace('"아...', '"[disappointed] 아...', 1)
        elif line_num == 40:
            # Amused observation
            if '웃음이 났다' in text:
                tagged_text = "[amused] " + text
        elif line_num == 41:
            # Obvious acting
            tagged_text = text.replace('"아니에요', '"[unconvincing] 아니에요', 1)
        elif line_num == 45:
            # Narrative conclusion with wry humor
            tagged_text = "[wry] " + text
            
        return tagged_text
    
    def generate_tts_with_tags(self, text: str, output_file: str, paragraph_num: int):
        """Generate TTS with audio tags"""
        endpoint = f"{self.base_url}/text-to-speech/{self.voice_id}"
        
        if len(text.strip()) < 10:
            print(f"  Skipping paragraph {paragraph_num}: too short")
            return None
        
        # V3 settings optimized for emotional delivery
        # V3 requires specific stability values: 0.0 (Creative), 0.5 (Natural), 1.0 (Robust)
        payload = {
            "text": text,
            "model_id": self.model_id,
            "voice_settings": {
                "stability": 0.0,  # Creative mode for maximum emotional expression
                "similarity_boost": 0.75,
                "style": 0.7,  # Higher for expressive delivery with tags
                "use_speaker_boost": True
            }
        }
        
        print(f"  Generating audio for line {paragraph_num}...")
        # Show preview without tags for clarity
        clean_text = re.sub(r'\[[^\]]+\]', '', text)
        print(f"    Text preview: {clean_text[:50]}...")
        if '[' in text:
            tags = re.findall(r'\[([^\]]+)\]', text)
            print(f"    Audio tags: {', '.join(tags)}")
        
        try:
            response = requests.post(
                endpoint,
                headers=self.headers,
                json=payload,
                timeout=60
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
            print(f"    ✗ Request timeout for line {paragraph_num}")
            return None
        except Exception as e:
            print(f"    ✗ Error: {e}")
            return None
    
    def process_story_with_tags(self, input_file: str, output_dir: str):
        """Process story file with emotional audio tags"""
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # Read the story text
        with open(input_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        # Process non-empty lines
        paragraphs = []
        for i, line in enumerate(lines, 1):
            line = line.strip()
            if line:
                tagged_line = self.analyze_and_tag_text(line, i)
                paragraphs.append((i, tagged_line))
        
        print(f"Found {len(paragraphs)} lines to process")
        print("=" * 50)
        
        audio_files = []
        failed_lines = []
        
        for line_num, tagged_text in paragraphs:
            output_file = output_path / f"line_{line_num:03d}.mp3"
            
            # Generate TTS with tags
            result = self.generate_tts_with_tags(tagged_text, str(output_file), line_num)
            
            if result:
                audio_files.append(result)
            else:
                failed_lines.append(line_num)
            
            # Rate limiting for V3 model
            if line_num < len(paragraphs):
                time.sleep(2)
        
        print("=" * 50)
        print(f"Processing complete!")
        print(f"  Successfully generated: {len(audio_files)} files")
        
        if failed_lines:
            print(f"  Failed lines: {failed_lines}")
        
        # Combine audio files if available
        if audio_files and len(audio_files) > 1:
            self.combine_audio_files(audio_files, output_path / "kiss_story_complete.mp3")
        
        # Save tagged text for reference
        self.save_tagged_text(paragraphs, output_path / "tagged_text.txt")
        
        return audio_files
    
    def save_tagged_text(self, paragraphs: List[Tuple[int, str]], output_file: Path):
        """Save the tagged text for reference"""
        with open(output_file, "w", encoding="utf-8") as f:
            for line_num, tagged_text in paragraphs:
                f.write(f"{line_num:03d}: {tagged_text}\n")
        print(f"  Tagged text saved to: {output_file}")
    
    def combine_audio_files(self, file_paths: list, output_file: Path):
        """Combine multiple audio files into one using ffmpeg"""
        import subprocess
        
        # Create concat list file
        list_file = output_file.parent / "concat_list.txt"
        
        try:
            with open(list_file, "w") as f:
                for path in file_paths:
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
            print("ℹ ffmpeg not found. Install ffmpeg to combine audio files.")
            print(f"  Individual line files are saved in: {output_file.parent}")


def main():
    print("ElevenLabs V3 TTS Converter with Audio Tags")
    print("=" * 50)
    
    # Initialize converter
    try:
        converter = EmotionalTTSConverter()
        print(f"✓ API key loaded from .env")
        print(f"✓ Using voice ID: {converter.voice_id}")
        print(f"✓ Model: {converter.model_id} (supports audio tags)")
        print("=" * 50)
    except ValueError as e:
        print(f"✗ Error: {e}")
        print("Please ensure ELEVENLABS_API_KEY is set in your .env file")
        return
    
    # Process the story
    input_file = "their_second_kiss.txt"
    output_dir = "kiss_story_audio"
    
    if not Path(input_file).exists():
        print(f"✗ Error: {input_file} not found")
        return
    
    print(f"Processing: {input_file}")
    print(f"Output directory: {output_dir}")
    print("Audio tags will be added based on emotional context")
    print("=" * 50)
    
    # Start processing
    audio_files = converter.process_story_with_tags(input_file, output_dir)
    
    if audio_files:
        print("\n✓ TTS conversion with audio tags completed!")
        print(f"  Audio files saved in: {output_dir}/")
        print(f"  Tagged text reference: {output_dir}/tagged_text.txt")
        if Path(f"{output_dir}/kiss_story_complete.mp3").exists():
            print(f"  Complete story: {output_dir}/kiss_story_complete.mp3")
    else:
        print("\n✗ TTS conversion failed")


if __name__ == "__main__":
    main()