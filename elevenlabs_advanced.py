"""
Advanced ElevenLabs V3 TTS Utilities
Includes voice matching, quality selection, and production workflows
"""

import os
import json
import wave
import subprocess
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib

class VoiceOptimizer:
    """Optimizes voice selection and settings for V3 model"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.elevenlabs.io/v1"
        self.headers = {"xi-api-key": api_key}
        
    def get_available_voices(self) -> List[Dict]:
        """Fetch all available voices"""
        import requests
        response = requests.get(
            f"{self.base_url}/voices",
            headers=self.headers
        )
        
        if response.status_code == 200:
            return response.json()["voices"]
        return []
    
    def match_voice_to_content(self, text: str, desired_traits: List[str]) -> str:
        """
        Match voice based on content and desired traits
        Following V3 best practices for voice matching
        """
        voices = self.get_available_voices()
        
        # Score voices based on traits
        scored_voices = []
        for voice in voices:
            score = 0
            labels = voice.get("labels", {})
            
            # Check for trait matches
            for trait in desired_traits:
                if trait.lower() in str(labels).lower():
                    score += 1
                if trait.lower() in voice.get("name", "").lower():
                    score += 0.5
            
            # Prefer voices with samples for better V3 performance
            if voice.get("samples"):
                score += 0.5
            
            scored_voices.append((voice, score))
        
        # Sort by score and return best match
        scored_voices.sort(key=lambda x: x[1], reverse=True)
        
        if scored_voices:
            best_voice = scored_voices[0][0]
            print(f"Selected voice: {best_voice['name']} (ID: {best_voice['voice_id']})")
            return best_voice["voice_id"]
        
        return None

class QualitySelector:
    """Automatically selects best generation from multiple attempts"""
    
    @staticmethod
    def analyze_audio_quality(file_path: str) -> Dict:
        """
        Analyze audio file for quality metrics
        Returns metrics for comparison
        """
        try:
            with wave.open(file_path, 'rb') as wav:
                frames = wav.readframes(-1)
                audio_data = np.frombuffer(frames, dtype=np.int16)
                
                # Calculate basic metrics
                metrics = {
                    "file": file_path,
                    "duration": len(audio_data) / wav.getframerate(),
                    "avg_amplitude": np.mean(np.abs(audio_data)),
                    "max_amplitude": np.max(np.abs(audio_data)),
                    "silence_ratio": np.sum(np.abs(audio_data) < 100) / len(audio_data),
                    "dynamic_range": np.std(audio_data)
                }
                
                return metrics
        except Exception as e:
            print(f"Error analyzing {file_path}: {e}")
            return None
    
    @staticmethod
    def select_best_generation(file_paths: List[str]) -> str:
        """
        Select best audio from multiple generations
        Based on V3 recommendation for multiple generation selection
        """
        analyses = []
        
        for path in file_paths:
            metrics = QualitySelector.analyze_audio_quality(path)
            if metrics:
                analyses.append(metrics)
        
        if not analyses:
            return file_paths[0] if file_paths else None
        
        # Score each file
        for analysis in analyses:
            score = 0
            
            # Prefer moderate silence ratio (natural pauses)
            if 0.1 < analysis["silence_ratio"] < 0.3:
                score += 2
            
            # Prefer good dynamic range (emotional expression)
            score += min(analysis["dynamic_range"] / 1000, 5)
            
            # Penalize too quiet or too loud
            if 1000 < analysis["avg_amplitude"] < 10000:
                score += 1
            
            analysis["score"] = score
        
        # Sort by score and return best
        analyses.sort(key=lambda x: x["score"], reverse=True)
        best = analyses[0]["file"]
        
        print(f"Selected best generation: {best}")
        print(f"  Score: {analyses[0]['score']:.2f}")
        print(f"  Dynamic range: {analyses[0]['dynamic_range']:.0f}")
        
        return best

class ProductionPipeline:
    """Production-ready pipeline for V3 TTS generation"""
    
    def __init__(self, api_key: str, cache_dir: str = "./tts_cache"):
        self.api_key = api_key
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        
        from elevenlabs_tts_automation import ElevenLabsV3Automation
        self.tts = ElevenLabsV3Automation(api_key)
        self.optimizer = VoiceOptimizer(api_key)
        self.selector = QualitySelector()
    
    def get_cache_key(self, text: str, voice_id: str, settings: Dict) -> str:
        """Generate cache key for TTS request"""
        content = f"{text}_{voice_id}_{json.dumps(settings, sort_keys=True)}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def process_with_cache(self, text: str, voice_id: str, **kwargs) -> str:
        """Process TTS with caching for efficiency"""
        cache_key = self.get_cache_key(text, voice_id, kwargs)
        cache_file = self.cache_dir / f"{cache_key}.mp3"
        
        if cache_file.exists():
            print(f"Using cached audio: {cache_file}")
            return str(cache_file)
        
        # Generate new audio
        from elevenlabs_tts_automation import TTSRequest
        request = TTSRequest(
            text=text,
            voice_id=voice_id,
            output_file=str(cache_file),
            **kwargs
        )
        
        result = self.tts.generate_tts(request, generations=1)
        return result
    
    def parallel_batch_process(self, items: List[Dict], max_workers: int = 5) -> List[str]:
        """
        Process multiple TTS requests in parallel
        Optimized for V3 model's processing capabilities
        """
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {}
            
            for item in items:
                future = executor.submit(
                    self.process_with_cache,
                    item["text"],
                    item["voice_id"],
                    **item.get("settings", {})
                )
                futures[future] = item
            
            for future in as_completed(futures):
                try:
                    result = future.result()
                    results.append(result)
                    print(f"Completed: {futures[future]['text'][:50]}...")
                except Exception as e:
                    print(f"Error processing: {e}")
        
        return results
    
    def create_audiobook_chapter(self, 
                                chapter_text: str, 
                                narrator_voice: str,
                                character_voices: Dict[str, str],
                                output_file: str):
        """
        Create audiobook chapter with multiple voices
        Optimized for V3's dramatic delivery capabilities
        """
        segments = []
        current_narrator_text = []
        
        lines = chapter_text.split("\n")
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Detect character dialogue (simple pattern)
            if line.startswith('"') and ':" ' in line:
                # Save narrator text if any
                if current_narrator_text:
                    narrator_segment = " ".join(current_narrator_text)
                    segments.append({
                        "text": narrator_segment,
                        "voice_id": narrator_voice,
                        "type": "narration"
                    })
                    current_narrator_text = []
                
                # Extract character and dialogue
                parts = line.split(':" ', 1)
                if len(parts) == 2:
                    character = parts[0].strip('"')
                    dialogue = parts[1].strip('"')
                    
                    voice_id = character_voices.get(character, narrator_voice)
                    segments.append({
                        "text": dialogue,
                        "voice_id": voice_id,
                        "type": "dialogue",
                        "character": character
                    })
            else:
                current_narrator_text.append(line)
        
        # Add remaining narrator text
        if current_narrator_text:
            narrator_segment = " ".join(current_narrator_text)
            segments.append({
                "text": narrator_segment,
                "voice_id": narrator_voice,
                "type": "narration"
            })
        
        # Generate audio for each segment
        audio_files = []
        for i, segment in enumerate(segments):
            output = f"{output_file}_segment_{i}.mp3"
            
            # Apply appropriate settings based on type
            if segment["type"] == "dialogue":
                # More expressive for dialogue
                settings = {"style": 0.8, "stability": 0.4}
            else:
                # More stable for narration
                settings = {"style": 0.3, "stability": 0.7}
            
            from elevenlabs_tts_automation import TTSRequest
            request = TTSRequest(
                text=segment["text"],
                voice_id=segment["voice_id"],
                output_file=output,
                **settings
            )
            
            result = self.tts.generate_tts(request, generations=2)
            if result:
                audio_files.append(result)
        
        # Combine audio files
        self.combine_audio_files(audio_files, output_file)
        return output_file
    
    def combine_audio_files(self, file_paths: List[str], output_file: str):
        """Combine multiple audio files into one"""
        # Create list file for ffmpeg
        list_file = "concat_list.txt"
        with open(list_file, "w") as f:
            for path in file_paths:
                f.write(f"file '{path}'\n")
        
        # Use ffmpeg to concatenate
        cmd = [
            "ffmpeg", "-f", "concat", "-safe", "0",
            "-i", list_file, "-c", "copy", output_file, "-y"
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            print(f"Combined audio saved to: {output_file}")
            
            # Clean up temporary files
            os.remove(list_file)
            for path in file_paths:
                if "segment" in path:
                    os.remove(path)
        except subprocess.CalledProcessError as e:
            print(f"Error combining audio files: {e}")
        except FileNotFoundError:
            print("ffmpeg not found. Please install ffmpeg to combine audio files.")

class EmotionalScriptProcessor:
    """Process scripts with emotional annotations for V3 model"""
    
    @staticmethod
    def parse_script(script_file: str) -> List[Dict]:
        """
        Parse script with emotional annotations
        Format: [emotion] Character: Dialogue
        """
        entries = []
        
        with open(script_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            
            # Parse emotion tag
            emotion = None
            if line.startswith("["):
                end_bracket = line.find("]")
                if end_bracket > 0:
                    emotion = line[1:end_bracket]
                    line = line[end_bracket + 1:].strip()
            
            # Parse character and dialogue
            if ":" in line:
                parts = line.split(":", 1)
                character = parts[0].strip()
                dialogue = parts[1].strip()
                
                entries.append({
                    "character": character,
                    "dialogue": dialogue,
                    "emotion": emotion
                })
        
        return entries
    
    @staticmethod
    def generate_from_script(script_file: str, 
                            character_voices: Dict[str, str],
                            output_dir: str):
        """Generate audio from emotional script"""
        entries = EmotionalScriptProcessor.parse_script(script_file)
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        api_key = os.getenv("ELEVENLABS_API_KEY")
        pipeline = ProductionPipeline(api_key)
        
        audio_files = []
        
        for i, entry in enumerate(entries):
            voice_id = character_voices.get(entry["character"])
            if not voice_id:
                print(f"No voice mapping for character: {entry['character']}")
                continue
            
            # Prepare text with emotion
            text = entry["dialogue"]
            if entry["emotion"]:
                text = f"[{entry['emotion']}] {text}"
            
            output_file = output_path / f"line_{i:03d}_{entry['character']}.mp3"
            
            # Generate with appropriate settings for emotion
            emotion_settings = {
                "angry": {"style": 0.9, "stability": 0.4},
                "sad": {"style": 0.7, "stability": 0.6},
                "happy": {"style": 0.8, "stability": 0.5},
                "calm": {"style": 0.2, "stability": 0.8},
                "excited": {"style": 1.0, "stability": 0.3}
            }
            
            settings = emotion_settings.get(entry.get("emotion"), 
                                          {"style": 0.5, "stability": 0.5})
            
            result = pipeline.process_with_cache(
                text, voice_id, **settings
            )
            
            if result:
                audio_files.append(result)
        
        return audio_files


# Example usage
def main():
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        print("Please set ELEVENLABS_API_KEY environment variable")
        return
    
    # Initialize pipeline
    pipeline = ProductionPipeline(api_key)
    
    # Example 1: Voice matching
    print("=== Voice Matching ===")
    optimizer = VoiceOptimizer(api_key)
    best_voice = optimizer.match_voice_to_content(
        "A thrilling adventure story",
        ["male", "deep", "narrative"]
    )
    
    # Example 2: Parallel batch processing
    print("\n=== Parallel Batch Processing ===")
    items = [
        {
            "text": "First paragraph of the story.",
            "voice_id": best_voice,
            "settings": {"style": 0.5}
        },
        {
            "text": "Second paragraph with more emotion.",
            "voice_id": best_voice,
            "settings": {"style": 0.8}
        }
    ]
    results = pipeline.parallel_batch_process(items, max_workers=3)
    
    # Example 3: Script processing
    print("\n=== Script Processing ===")
    
    # Create sample script
    with open("sample_script.txt", "w") as f:
        f.write("[angry] John: I can't believe you did this!\n")
        f.write("[sad] Mary: I'm so sorry, I didn't mean to...\n")
        f.write("[calm] John: Let's talk about this rationally.\n")
        f.write("[hopeful] Mary: Do you think we can work it out?\n")
    
    character_voices = {
        "John": "voice_id_1",
        "Mary": "voice_id_2"
    }
    
    EmotionalScriptProcessor.generate_from_script(
        "sample_script.txt",
        character_voices,
        "script_output"
    )


if __name__ == "__main__":
    main()