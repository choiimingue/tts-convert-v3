"""
Improved TTS converter with better audio tag handling for ElevenLabs V3
Prevents tags from being read aloud
"""

import os
import requests
import time
import re
from pathlib import Path
from dotenv import load_dotenv
from typing import List, Tuple, Optional

load_dotenv()

class ImprovedTTSConverter:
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
        
        # Create session with connection pooling for better reliability
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        # Configure retry adapter
        from requests.adapters import HTTPAdapter
        try:
            from urllib3.util.retry import Retry
        except ImportError:
            from requests.packages.urllib3.util.retry import Retry
        
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(
            max_retries=retry_strategy,
            pool_connections=10,
            pool_maxsize=10
        )
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)
        
        # System prompt to help model understand audio tags (experimental)
        self.system_prompt = """
        <instructions>
        You are a professional narrator. Text in square brackets like [whispers] or [excited] 
        are performance directions, not words to be spoken. Apply these emotional directions 
        to your delivery but do not read them aloud.
        </instructions>
        
        """
    
    def preprocess_text_with_tags(self, text: str, method: str = "spacing") -> str:
        """
        Preprocess text to prevent tag reading
        Methods:
        - spacing: Add subtle spacing around tags
        - punctuation: Use punctuation to separate tags
        - prefix: Add system prefix
        - clean: Remove tags and use voice settings instead
        """
        
        if method == "spacing":
            # Add subtle spacing and punctuation around tags
            # [excited] Hello -> ... [excited] Hello
            text = re.sub(r'(\[[\w\s]+\])', r' \1 ', text)
            text = re.sub(r'\s+', ' ', text)  # Clean up extra spaces
            
        elif method == "punctuation":
            # Use punctuation to clearly separate tags from speech
            # Convert: [excited] "Hello" -> [excited]. "Hello"
            text = re.sub(r'(\[[\w\s]+\])\s*"', r'\1. "', text)
            text = re.sub(r'(\[[\w\s]+\])\s*([가-힣])', r'\1. \2', text)
            
        elif method == "prefix":
            # Add system prompt prefix
            if not text.startswith("<"):
                text = self.system_prompt + text
                
        elif method == "clean":
            # Extract tags and remove them from text
            tags = re.findall(r'\[([^\]]+)\]', text)
            clean_text = re.sub(r'\[[^\]]+\]', '', text).strip()
            # Return clean text with tag metadata
            return clean_text, tags
        
        return text
    
    def apply_voice_settings_for_tags(self, tags: List[str]) -> dict:
        """
        Convert audio tags to voice settings
        This avoids tag reading by using settings instead
        """
        # Default settings
        settings = {
            "stability": 0.5,
            "similarity_boost": 0.75,
            "style": 0.5,
            "use_speaker_boost": True
        }
        
        # Adjust based on detected tags
        if any(tag in ['excited', 'cheerful', 'enthusiastic'] for tag in tags):
            settings["stability"] = 0.0  # Creative mode
            settings["style"] = 0.8
        elif any(tag in ['whispers', 'quiet', 'soft'] for tag in tags):
            settings["stability"] = 0.5
            settings["style"] = 0.3
        elif any(tag in ['angry', 'frustrated', 'assertive'] for tag in tags):
            settings["stability"] = 0.0
            settings["style"] = 0.9
        elif any(tag in ['sad', 'disappointed', 'melancholy'] for tag in tags):
            settings["stability"] = 0.5
            settings["style"] = 0.6
        elif any(tag in ['nervous', 'anxious', 'worried'] for tag in tags):
            settings["stability"] = 0.0
            settings["style"] = 0.7
        elif any(tag in ['sarcastic', 'ironic', 'wry'] for tag in tags):
            settings["stability"] = 0.5
            settings["style"] = 0.7
            
        return settings
    
    def test_tag_methods(self, test_text: str) -> dict:
        """
        Test different tag handling methods
        Returns results for comparison
        """
        methods = ["spacing", "punctuation", "prefix", "clean"]
        results = {}
        
        for method in methods:
            if method == "clean":
                clean_text, tags = self.preprocess_text_with_tags(test_text, method)
                results[method] = {
                    "text": clean_text,
                    "tags": tags,
                    "settings": self.apply_voice_settings_for_tags(tags)
                }
            else:
                processed = self.preprocess_text_with_tags(test_text, method)
                results[method] = {"text": processed}
        
        return results
    
    def generate_tts_safe(self, text: str, output_file: str, method: str = "clean", max_retries: int = 3):
        """
        Generate TTS with safe tag handling and retry logic
        """
        endpoint = f"{self.base_url}/text-to-speech/{self.voice_id}"
        
        # Process text based on method
        if method == "clean":
            # Method 1: Remove tags and use voice settings
            clean_text, tags = self.preprocess_text_with_tags(text, method)
            voice_settings = self.apply_voice_settings_for_tags(tags)
            final_text = clean_text
            print(f"  Using clean method - Tags detected: {tags}")
        else:
            # Method 2: Keep tags but preprocess
            final_text = self.preprocess_text_with_tags(text, method)
            voice_settings = {
                "stability": 0.5,
                "similarity_boost": 0.75,
                "style": 0.6,
                "use_speaker_boost": True
            }
            print(f"  Using {method} method")
        
        payload = {
            "text": final_text,
            "model_id": self.model_id,
            "voice_settings": voice_settings
        }
        
        # Add prompt if using v3
        if self.model_id == "eleven_v3" and method == "prefix":
            # Some voices may respond to prompt prefixes
            payload["prompt"] = "Do not read text in square brackets aloud."
        
        print(f"  Generating audio...")
        preview = final_text[:80] + "..." if len(final_text) > 80 else final_text
        print(f"    Preview: {preview}")
        print(f"    Voice settings: stability={voice_settings['stability']}, style={voice_settings['style']}")
        
        # Retry logic with exponential backoff
        for attempt in range(max_retries):
            try:
                # Increase timeout for each retry
                timeout = 120 + (attempt * 60)  # 120s, 180s, 240s
                
                if attempt > 0:
                    wait_time = 5 * (2 ** (attempt - 1))  # 5s, 10s, 20s
                    print(f"    Retry {attempt}/{max_retries-1} after {wait_time}s wait...")
                    time.sleep(wait_time)
                
                response = self.session.post(
                    endpoint,
                    json=payload,
                    timeout=timeout
                )
                
                if response.status_code == 200:
                    with open(output_file, "wb") as f:
                        f.write(response.content)
                    print(f"    ✓ Saved to: {output_file}")
                    return True
                elif response.status_code == 429:  # Rate limit
                    print(f"    Rate limited. Waiting 30s...")
                    time.sleep(30)
                    continue
                else:
                    print(f"    ✗ Error {response.status_code}: {response.text}")
                    if attempt < max_retries - 1:
                        continue
                    return False
                    
            except requests.exceptions.Timeout:
                print(f"    ✗ Timeout after {timeout}s (attempt {attempt + 1}/{max_retries})")
                if attempt < max_retries - 1:
                    continue
                return False
            except requests.exceptions.ConnectionError as e:
                print(f"    ✗ Connection error: {e}")
                if attempt < max_retries - 1:
                    print(f"    Waiting 10s before retry...")
                    time.sleep(10)
                    continue
                return False
            except Exception as e:
                print(f"    ✗ Unexpected error: {e}")
                return False
        
        return False
    
    def process_story_safely(self, input_file: str, output_dir: str, method: str = "clean"):
        """
        Process story with safe tag handling and progress tracking
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        with open(input_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        # Group into paragraphs
        paragraphs = self.group_paragraphs_with_tags(lines)
        
        print(f"Processing {len(paragraphs)} paragraphs with {method} method")
        print("=" * 50)
        
        audio_files = []
        failed_paragraphs = []
        
        for i, (text, line_nums) in enumerate(paragraphs, 1):
            output_file = output_path / f"paragraph_{i:02d}.mp3"
            
            # Check if file already exists (resume capability)
            if output_file.exists():
                print(f"\nParagraph {i} already exists, skipping...")
                audio_files.append(str(output_file))
                continue
            
            print(f"\nParagraph {i}/{len(paragraphs)} (lines {line_nums[0]}-{line_nums[-1]}):")
            print(f"Progress: [{'=' * (i-1)}{'>' if i < len(paragraphs) else '='}{'.' * (len(paragraphs) - i)}] {i}/{len(paragraphs)}")
            
            success = self.generate_tts_safe(text, str(output_file), method)
            
            if success:
                audio_files.append(str(output_file))
            else:
                failed_paragraphs.append(i)
                print(f"    ⚠ Will retry failed paragraphs at the end")
            
            # Adaptive rate limiting based on success
            if i < len(paragraphs):
                if success:
                    time.sleep(5)  # Normal wait between successful requests
                else:
                    time.sleep(10)  # Longer wait after failure
        
        # Retry failed paragraphs once more
        if failed_paragraphs:
            print("\n" + "=" * 50)
            print(f"Retrying {len(failed_paragraphs)} failed paragraphs...")
            time.sleep(15)  # Wait before retrying
            
            for i in failed_paragraphs:
                text, line_nums = paragraphs[i-1]
                output_file = output_path / f"paragraph_{i:02d}.mp3"
                
                print(f"\nRetrying Paragraph {i} (lines {line_nums[0]}-{line_nums[-1]}):")
                success = self.generate_tts_safe(text, str(output_file), method, max_retries=2)
                
                if success:
                    audio_files.append(str(output_file))
                    failed_paragraphs.remove(i)
                
                time.sleep(5)
        
        print("\n" + "=" * 50)
        print(f"Generated {len(audio_files)} audio files")
        if failed_paragraphs:
            print(f"Failed paragraphs: {failed_paragraphs}")
        
        # Combine if multiple files
        if len(audio_files) > 1:
            self.combine_audio_files(audio_files, output_path / f"complete_{method}.mp3")
        
        return audio_files
    
    def group_paragraphs_with_tags(self, lines: List[str]) -> List[Tuple[str, List[int]]]:
        """
        Group lines into paragraphs with strategic tag placement
        """
        paragraphs = []
        
        # Paragraph 1: Introduction
        p1 = " ".join([lines[i].strip() for i in range(0, 4)])
        paragraphs.append((p1, list(range(1, 5))))
        
        # Paragraph 2: Park Junseok's visit with tags at sentence boundaries
        p2_lines = [lines[i].strip() for i in range(4, 12)]
        p2 = " ".join(p2_lines)
        # Place tags at natural pauses
        p2 = p2.replace('그녀는 미소를 지으며 물었다,', '[friendly] 그녀는 미소를 지으며 물었다,')
        p2 = p2.replace('"아니요, 오늘은 혼자 왔어요."', '[casual] "아니요, 오늘은 혼자 왔어요."')
        p2 = p2.replace('"미리미리 준비해두는 스타일이라서요,"', '[nervous] "미리미리 준비해두는 스타일이라서요,"')
        paragraphs.append((p2, list(range(5, 13))))
        
        # Continue with other paragraphs...
        # Paragraph 3
        p3 = " ".join([lines[i].strip() for i in range(12, 17)])
        paragraphs.append((p3, list(range(13, 18))))
        
        # Paragraph 4
        p4 = " ".join([lines[i].strip() for i in range(17, 22)])
        p4 = p4.replace('"야 서희야, 너 뭔 비밀이 있어?"', '[suspicious] "야 서희야, 너 뭔 비밀이 있어?"')
        paragraphs.append((p4, list(range(18, 23))))
        
        # Paragraph 5
        p5 = " ".join([lines[i].strip() for i in range(22, 28)])
        p5 = p5.replace('서희가 놀란 목소리로 물었다,', '[surprised] 서희가 놀란 목소리로 물었다,')
        p5 = p5.replace('소영은 잠깐 머뭇거리더니 급하게 대답했다.', '[nervous] 소영은 잠깐 머뭇거리더니 급하게 대답했다.')
        paragraphs.append((p5, list(range(23, 29))))
        
        # Paragraph 6
        p6 = " ".join([lines[i].strip() for i in range(28, 36)])
        p6 = p6.replace('"소영 선생님, 솔직히 말씀해주세요.', '[assertive] "소영 선생님, 솔직히 말씀해주세요.')
        p6 = p6.replace('"없어요! 정말 아무것도 없어요!"', '[flustered] "없어요! 정말 아무것도 없어요!"')
        paragraphs.append((p6, list(range(29, 37))))
        
        # Paragraph 7
        p7 = " ".join([lines[i].strip() for i in range(36, 41)])
        p7 = p7.replace('우울해하는 소영을 보며 서희는 웃음이 났다.', '[amused] 우울해하는 소영을 보며 서희는 웃음이 났다.')
        paragraphs.append((p7, list(range(37, 42))))
        
        # Paragraph 8
        p8 = " ".join([lines[i].strip() for i in range(41, 45)])
        paragraphs.append((p8, list(range(42, 46))))
        
        return paragraphs
    
    def combine_audio_files(self, file_paths: list, output_file: Path):
        """Combine audio files with smooth transitions"""
        import subprocess
        
        list_file = output_file.parent / "concat_list.txt"
        
        try:
            with open(list_file, "w") as f:
                for path in file_paths:
                    abs_path = Path(path).absolute()
                    f.write(f"file '{abs_path}'\n")
            
            print(f"\nCombining {len(file_paths)} audio files...")
            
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
            
            list_file.unlink()
            
        except Exception as e:
            print(f"Error combining files: {e}")


def test_tag_methods():
    """Test different methods to prevent tag reading"""
    converter = ImprovedTTSConverter()
    
    # Test text with tags
    test_text = '[excited] "안녕하세요!" 그녀가 말했다. [whispers] "비밀이 있어요."'
    
    print("Testing different tag handling methods:")
    print("=" * 50)
    print(f"Original text: {test_text}")
    print("=" * 50)
    
    results = converter.test_tag_methods(test_text)
    
    for method, result in results.items():
        print(f"\n{method.upper()} method:")
        print(f"  Processed: {result['text']}")
        if 'tags' in result:
            print(f"  Tags extracted: {result['tags']}")
        if 'settings' in result:
            print(f"  Voice settings: stability={result['settings']['stability']}, style={result['settings']['style']}")


def main():
    print("ElevenLabs V3 Improved TTS Converter")
    print("Prevents audio tags from being read aloud")
    print("=" * 50)
    
    try:
        converter = ImprovedTTSConverter()
        print(f"✓ API key loaded")
        print(f"✓ Voice ID: {converter.voice_id}")
        print("=" * 50)
    except ValueError as e:
        print(f"✗ Error: {e}")
        return
    
    # Test different methods
    print("\nAvailable methods to prevent tag reading:")
    print("1. clean - Remove tags and adjust voice settings (RECOMMENDED)")
    print("2. spacing - Add spacing around tags")
    print("3. punctuation - Add punctuation after tags")
    print("4. prefix - Add system prompt prefix")
    
    # Process with the best method
    input_file = "their_second_kiss.txt"
    output_dir = "kiss_story_improved"
    
    if not Path(input_file).exists():
        print(f"\n✗ Error: {input_file} not found")
        return
    
    print(f"\nProcessing: {input_file}")
    print(f"Output directory: {output_dir}")
    print("Using CLEAN method (removes tags, adjusts voice settings)")
    print("=" * 50)
    
    audio_files = converter.process_story_safely(input_file, output_dir, method="clean")
    
    if audio_files:
        print("\n✓ TTS conversion completed!")
        print("Tags have been converted to voice settings to prevent reading")
    else:
        print("\n✗ Conversion failed")


if __name__ == "__main__":
    # Run test first
    test_tag_methods()
    print("\n" + "=" * 70 + "\n")
    
    # Then run main conversion
    main()