"""
Convert their_second_kiss.txt to TTS with natural paragraph grouping and audio tags
Using ElevenLabs V3 model for smooth, expressive narration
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

class ParagraphTTSConverter:
    def __init__(self):
        self.api_key = os.getenv("ELEVENLABS_API_KEY")
        if not self.api_key:
            raise ValueError("ELEVENLABS_API_KEY not found in .env file")
        
        self.base_url = "https://api.elevenlabs.io/v1"
        self.headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json"
        }
        self.voice_id = "vAK5DVufAHeCWJQcBFre"
        self.model_id = "eleven_v3"
        
    def group_into_paragraphs(self, lines: List[str]) -> List[Tuple[str, List[int]]]:
        """
        Group lines into natural paragraphs for smoother narration
        Returns list of (paragraph_text, line_numbers)
        """
        paragraphs = []
        
        # Paragraph 1: Introduction (lines 1-4)
        p1 = " ".join([lines[i].strip() for i in range(0, 4)])
        paragraphs.append((p1, list(range(1, 5))))
        
        # Paragraph 2: Park Junseok's visit (lines 5-12)
        p2 = " ".join([lines[i].strip() for i in range(4, 12)])
        # Add dialogue tags
        p2 = p2.replace('"박 선생님', '"[friendly] 박 선생님')
        p2 = p2.replace('"아니요, 오늘은', '"[casual] 아니요, 오늘은')
        p2 = p2.replace('"네."', '"[agreeable] 네."')
        p2 = p2.replace('"그런데 혼자', '"[curious] 그런데 혼자')
        p2 = p2.replace('"미리미리', '"[laughs nervously] 미리미리')
        paragraphs.append((p2, list(range(5, 13))))
        
        # Paragraph 3: Pattern emerges (lines 13-17)
        p3 = " ".join([lines[i].strip() for i in range(12, 17)])
        paragraphs.append((p3, list(range(13, 18))))
        
        # Paragraph 4: Manager and coworker suspicion (lines 18-22)
        p4 = " ".join([lines[i].strip() for i in range(17, 22)])
        p4 = p4.replace('"야 서희야', '"[suspicious] 야 서희야')
        paragraphs.append((p4, list(range(18, 23))))
        
        # Paragraph 5: Han Soyoung's visit - first part (lines 23-28)
        p5 = " ".join([lines[i].strip() for i in range(22, 28)])
        p5 = p5.replace('"소영 선생님도', '"[surprised] 소영 선생님도')
        p5 = p5.replace('"아, 아니에요', '"[nervous] 아, 아니에요')
        paragraphs.append((p5, list(range(23, 29))))
        
        # Paragraph 6: Confrontation (lines 29-36)
        p6 = " ".join([lines[i].strip() for i in range(28, 36)])
        p6 = p6.replace('"소영 선생님, 솔직히', '"[assertive] 소영 선생님, 솔직히')
        p6 = p6.replace('"아무것도 안', '"[defensive] 아무것도 안')
        p6 = p6.replace('"또 다른', '"[suspicious] 또 다른')
        p6 = p6.replace('"없어요!', '"[flustered] 없어요!')
        paragraphs.append((p6, list(range(29, 37))))
        
        # Paragraph 7: Resolution attempt (lines 37-41)
        p7 = " ".join([lines[i].strip() for i in range(36, 41)])
        p7 = p7.replace('"아... 네', '"[disappointed] 아... 네')
        p7 = p7.replace('우울해하는 소영을 보며 서희는 웃음이 났다', '[amused] 우울해하는 소영을 보며 서희는 웃음이 났다')
        p7 = p7.replace('"아니에요, 실망', '"[unconvincing] 아니에요, 실망')
        paragraphs.append((p7, list(range(37, 42))))
        
        # Paragraph 8: Conclusion (lines 42-45)
        p8 = " ".join([lines[i].strip() for i in range(41, 45)])
        p8 = p8.replace('서희에게는 까칠한 수호천사가 있었다', '[wry] 서희에게는 까칠한 수호천사가 있었다')
        paragraphs.append((p8, list(range(42, 46))))
        
        return paragraphs
    
    def generate_paragraph_tts(self, text: str, output_file: str, paragraph_num: int):
        """Generate TTS for a paragraph with appropriate settings"""
        endpoint = f"{self.base_url}/text-to-speech/{self.voice_id}"
        
        # V3 settings for natural narration
        payload = {
            "text": text,
            "model_id": self.model_id,
            "voice_settings": {
                "stability": 0.5,  # Natural mode for balanced narration
                "similarity_boost": 0.75,
                "style": 0.6,  # Moderate expressiveness
                "use_speaker_boost": True
            }
        }
        
        print(f"  Generating audio for paragraph {paragraph_num}...")
        # Show preview
        clean_text = re.sub(r'\[[^\]]+\]', '', text)
        preview = clean_text[:80] + "..." if len(clean_text) > 80 else clean_text
        print(f"    Preview: {preview}")
        
        # Count audio tags
        tags = re.findall(r'\[([^\]]+)\]', text)
        if tags:
            print(f"    Audio tags: {', '.join(set(tags))}")
        
        try:
            response = requests.post(
                endpoint,
                headers=self.headers,
                json=payload,
                timeout=90  # Longer timeout for paragraphs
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
    
    def process_story(self, input_file: str, output_dir: str):
        """Process story with natural paragraph grouping"""
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # Read the story
        with open(input_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        # Group into paragraphs
        paragraphs = self.group_into_paragraphs(lines)
        
        print(f"Grouped {len(lines)} lines into {len(paragraphs)} natural paragraphs")
        print("=" * 50)
        
        audio_files = []
        failed_paragraphs = []
        
        for i, (paragraph_text, line_nums) in enumerate(paragraphs, 1):
            output_file = output_path / f"paragraph_{i:02d}.mp3"
            print(f"\nParagraph {i} (lines {line_nums[0]}-{line_nums[-1]}):")
            
            # Generate TTS
            result = self.generate_paragraph_tts(
                paragraph_text, 
                str(output_file), 
                i
            )
            
            if result:
                audio_files.append(result)
            else:
                failed_paragraphs.append(i)
            
            # Rate limiting for V3
            if i < len(paragraphs):
                time.sleep(3)
        
        print("\n" + "=" * 50)
        print(f"Processing complete!")
        print(f"  Successfully generated: {len(audio_files)} paragraphs")
        
        if failed_paragraphs:
            print(f"  Failed paragraphs: {failed_paragraphs}")
        
        # Combine audio files
        if audio_files and len(audio_files) > 1:
            self.combine_audio_files(audio_files, output_path / "story_complete.mp3")
        
        # Save paragraph breakdown for reference
        self.save_paragraph_breakdown(paragraphs, output_path / "paragraph_breakdown.txt")
        
        return audio_files
    
    def save_paragraph_breakdown(self, paragraphs: List[Tuple[str, List[int]]], output_file: Path):
        """Save paragraph breakdown for reference"""
        with open(output_file, "w", encoding="utf-8") as f:
            for i, (text, line_nums) in enumerate(paragraphs, 1):
                f.write(f"=== Paragraph {i} (Lines {line_nums[0]}-{line_nums[-1]}) ===\n")
                clean_text = re.sub(r'\[[^\]]+\]', '', text)
                f.write(f"{clean_text}\n\n")
        print(f"  Paragraph breakdown saved to: {output_file}")
    
    def combine_audio_files(self, file_paths: list, output_file: Path):
        """Combine audio files using ffmpeg"""
        import subprocess
        
        list_file = output_file.parent / "concat_list.txt"
        
        try:
            with open(list_file, "w") as f:
                for path in file_paths:
                    abs_path = Path(path).absolute()
                    f.write(f"file '{abs_path}'\n")
            
            print("\nCombining audio files...")
            
            # Add small crossfade for smoother transitions
            cmd = [
                "ffmpeg", "-f", "concat", "-safe", "0",
                "-i", str(list_file),
                "-af", "apad=pad_dur=0.2",  # Add small padding between segments
                "-c:a", "libmp3lame", "-b:a", "192k",
                str(output_file), 
                "-y",
                "-loglevel", "error"
            ]
            
            subprocess.run(cmd, check=True)
            print(f"✓ Combined audio saved to: {output_file}")
            
            # Clean up
            list_file.unlink()
            
        except subprocess.CalledProcessError as e:
            print(f"✗ Error combining audio: {e}")
        except FileNotFoundError:
            print("ℹ ffmpeg not found. Install ffmpeg to combine audio files.")
            print(f"  Individual paragraph files saved in: {output_file.parent}")


def main():
    print("ElevenLabs V3 Paragraph-Based TTS Converter")
    print("=" * 50)
    
    # Initialize converter
    try:
        converter = ParagraphTTSConverter()
        print(f"✓ API key loaded")
        print(f"✓ Voice ID: {converter.voice_id}")
        print(f"✓ Model: {converter.model_id}")
        print("=" * 50)
    except ValueError as e:
        print(f"✗ Error: {e}")
        return
    
    # Process the story
    input_file = "their_second_kiss.txt"
    output_dir = "kiss_story_paragraphs"
    
    if not Path(input_file).exists():
        print(f"✗ Error: {input_file} not found")
        return
    
    print(f"Processing: {input_file}")
    print(f"Output directory: {output_dir}")
    print("Grouping lines into natural paragraphs for smoother narration")
    print("=" * 50)
    
    # Start processing
    audio_files = converter.process_story(input_file, output_dir)
    
    if audio_files:
        print("\n✓ TTS conversion completed successfully!")
        print(f"  Audio files saved in: {output_dir}/")
        print(f"  Paragraph breakdown: {output_dir}/paragraph_breakdown.txt")
        if Path(f"{output_dir}/story_complete.mp3").exists():
            print(f"  Complete story: {output_dir}/story_complete.mp3")
    else:
        print("\n✗ TTS conversion failed")


if __name__ == "__main__":
    main()