"""
ElevenLabs V3 Alpha TTS Automation Script
Supports both single TTS and Text-to-Dialogue generation
"""

import os
import json
import time
from typing import List, Dict, Optional
from dataclasses import dataclass
import requests
from pathlib import Path

@dataclass
class TTSRequest:
    """Single TTS request configuration"""
    text: str
    voice_id: str
    output_file: str
    emotion_tags: Optional[str] = None
    stability: float = 0.5  # 0-1, higher = more consistent
    similarity_boost: float = 0.75  # 0-1, higher = more similar to original
    style: float = 0.0  # 0-1, higher = more expressive
    use_speaker_boost: bool = True

@dataclass
class DialogueEntry:
    """Single dialogue entry for Text-to-Dialogue"""
    text: str
    voice_id: str
    emotion: Optional[str] = None

class ElevenLabsV3Automation:
    """Automates TTS generation using ElevenLabs V3 Alpha model"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.elevenlabs.io/v1"
        self.headers = {
            "xi-api-key": api_key,
            "Content-Type": "application/json"
        }
        self.v3_model_id = "eleven_turbo_v2_5"  # Use appropriate V3 model ID
        
    def generate_tts(self, request: TTSRequest, generations: int = 3) -> str:
        """
        Generate TTS with multiple attempts for best quality
        V3 Alpha recommendation: Generate multiple versions and select best
        """
        endpoint = f"{self.base_url}/text-to-speech/{request.voice_id}"
        
        # Add emotion tags if specified
        text = request.text
        if request.emotion_tags:
            text = f"{request.emotion_tags} {text}"
        
        # Ensure text is > 250 characters for better consistency (best practice)
        if len(text) < 250:
            print(f"Warning: Text length ({len(text)} chars) is below recommended 250 chars")
        
        payload = {
            "text": text,
            "model_id": self.v3_model_id,
            "voice_settings": {
                "stability": request.stability,
                "similarity_boost": request.similarity_boost,
                "style": request.style,
                "use_speaker_boost": request.use_speaker_boost
            }
        }
        
        best_audio = None
        
        for i in range(generations):
            print(f"Generating version {i+1}/{generations}...")
            
            response = requests.post(
                endpoint,
                headers=self.headers,
                json=payload
            )
            
            if response.status_code == 200:
                audio_data = response.content
                
                # Save temporary file for review
                temp_file = f"{request.output_file}.gen{i+1}.mp3"
                with open(temp_file, "wb") as f:
                    f.write(audio_data)
                print(f"  Saved to: {temp_file}")
                
                if i == 0:
                    best_audio = audio_data
            else:
                print(f"  Error: {response.status_code} - {response.text}")
        
        # Save the first generation as final (user can choose from temp files)
        if best_audio:
            with open(request.output_file, "wb") as f:
                f.write(best_audio)
            print(f"Final audio saved to: {request.output_file}")
            return request.output_file
        
        return None
    
    def generate_dialogue(self, entries: List[DialogueEntry], output_file: str) -> str:
        """
        Generate multi-voice dialogue using Text-to-Dialogue API
        """
        endpoint = f"{self.base_url}/text-to-dialogue"
        
        # Prepare dialogue inputs
        inputs = []
        for entry in entries:
            text = entry.text
            if entry.emotion:
                text = f"[{entry.emotion}] {text}"
            
            inputs.append({
                "text": text,
                "voice_id": entry.voice_id
            })
        
        payload = {
            "model_id": self.v3_model_id,
            "inputs": inputs
        }
        
        response = requests.post(
            endpoint,
            headers=self.headers,
            json=payload
        )
        
        if response.status_code == 200:
            with open(output_file, "wb") as f:
                f.write(response.content)
            print(f"Dialogue saved to: {output_file}")
            return output_file
        else:
            print(f"Error: {response.status_code} - {response.text}")
            return None
    
    def batch_process_texts(self, texts_file: str, voice_id: str, output_dir: str):
        """
        Process multiple texts from a file
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        with open(texts_file, "r", encoding="utf-8") as f:
            texts = f.readlines()
        
        results = []
        for i, text in enumerate(texts):
            text = text.strip()
            if not text:
                continue
            
            print(f"\nProcessing text {i+1}/{len(texts)}...")
            
            request = TTSRequest(
                text=text,
                voice_id=voice_id,
                output_file=str(output_path / f"audio_{i+1}.mp3")
            )
            
            result = self.generate_tts(request, generations=2)
            results.append(result)
            
            # Rate limiting
            time.sleep(0.5)
        
        return results
    
    def optimize_for_emotion(self, text: str, voice_id: str, emotion: str, output_file: str):
        """
        Optimize TTS generation for specific emotional delivery
        """
        # Emotion-specific settings based on V3 best practices
        emotion_settings = {
            "cheerful": {"stability": 0.3, "style": 0.8, "tags": "[cheerfully]"},
            "sad": {"stability": 0.6, "style": 0.7, "tags": "[sad]"},
            "angry": {"stability": 0.4, "style": 0.9, "tags": "[angrily]"},
            "calm": {"stability": 0.8, "style": 0.2, "tags": "[calmly]"},
            "excited": {"stability": 0.2, "style": 1.0, "tags": "[excitedly]"},
            "nervous": {"stability": 0.5, "style": 0.6, "tags": "[stuttering]"}
        }
        
        settings = emotion_settings.get(emotion, {})
        
        request = TTSRequest(
            text=text,
            voice_id=voice_id,
            output_file=output_file,
            emotion_tags=settings.get("tags", ""),
            stability=settings.get("stability", 0.5),
            style=settings.get("style", 0.5)
        )
        
        return self.generate_tts(request, generations=3)


# Example usage
def main():
    # Load API key from environment
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        print("Please set ELEVENLABS_API_KEY environment variable")
        return
    
    # Initialize automation
    tts = ElevenLabsV3Automation(api_key)
    
    # Example 1: Simple TTS generation with multiple versions
    print("=== Example 1: Simple TTS ===")
    request = TTSRequest(
        text="Welcome to the future of text-to-speech technology. The Eleven Labs V3 Alpha model brings unprecedented emotional depth and expressiveness to synthetic speech, supporting over 70 languages with remarkable clarity and natural intonation. This revolutionary model transforms how we think about audio content creation.",
        voice_id="9BWtsMINqrJLrRacOk9x",  # Replace with actual voice ID
        output_file="simple_tts.mp3"
    )
    tts.generate_tts(request)
    
    # Example 2: Emotional dialogue generation
    print("\n=== Example 2: Emotional Dialogue ===")
    dialogue = [
        DialogueEntry("Hello! How are you doing today?", "voice1_id", "cheerful"),
        DialogueEntry("I'm... I'm doing okay, I guess.", "voice2_id", "nervous"),
        DialogueEntry("Is everything alright? You sound worried.", "voice1_id", "concerned"),
        DialogueEntry("Yeah, just have a big presentation tomorrow.", "voice2_id", "anxious")
    ]
    tts.generate_dialogue(dialogue, "dialogue.mp3")
    
    # Example 3: Batch processing
    print("\n=== Example 3: Batch Processing ===")
    # Create sample texts file
    with open("texts.txt", "w") as f:
        f.write("First paragraph of content to be converted to speech.\n")
        f.write("Second paragraph with different emotional context.\n")
        f.write("Third paragraph concluding the narrative.\n")
    
    tts.batch_process_texts("texts.txt", "voice_id", "output_audio")
    
    # Example 4: Emotion-optimized generation
    print("\n=== Example 4: Emotion Optimization ===")
    emotions = ["cheerful", "sad", "calm", "excited"]
    base_text = "The weather today is absolutely beautiful, and I can't wait to go outside."
    
    for emotion in emotions:
        output = f"emotion_{emotion}.mp3"
        print(f"Generating {emotion} version...")
        tts.optimize_for_emotion(base_text, "voice_id", emotion, output)


if __name__ == "__main__":
    main()