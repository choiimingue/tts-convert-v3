"""
ElevenLabs V3를 위한 향상된 TTS 변환기
"""

import os
import requests
import time
import re
import shutil
import argparse
from pathlib import Path
from dotenv import load_dotenv
from typing import List, Tuple, Optional

load_dotenv()

class ImprovedTTSConverter:
    def __init__(self, model_id: str = "eleven_v3", chunk_size: int = 1000, 
                 rate_limit_delay: int = 5):
        """
        설정 가능한 매개변수로 TTS 변환기 초기화
        
        Args:
            model_id: 사용할 ElevenLabs 모델 (기본값: eleven_v3)
            chunk_size: 오디오 청크당 최대 문자 수
            rate_limit_delay: 요청 간 지연 시간(초)
        """
        self.api_key = os.getenv("ELEVENLABS_API_KEY")
        if not self.api_key:
            raise ValueError("ELEVENLABS_API_KEY not found in .env file")
        
        self.voice_id = os.getenv("ELEVENLABS_VOICE_ID")
        if not self.voice_id:
            raise ValueError("ELEVENLABS_VOICE_ID not found in .env file")
        
        self.base_url = "https://api.elevenlabs.io/v1"
        self.headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json"
        }
        self.model_id = model_id
        self.chunk_size = chunk_size
        self.rate_limit_delay = rate_limit_delay
        
        # 안정성 향상을 위한 커넥션 풀링을 사용한 세션 생성
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        # 재시도 어댑터 설정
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
    
    def _validate_file_path(self, file_path: str, check_exists: bool = False) -> Path:
        """
        디렉토리 순회 공격을 방지하기 위한 파일 경로 검증 및 정리
        """
        try:
            path = Path(file_path).resolve()
            
            # 디렉토리 순회 시도 확인
            if ".." in str(path) or str(path).startswith("/"):
                # 절대 경로는 허용하되 합리적인 위치에 있는지 검증
                if not (str(path).startswith(str(Path.cwd())) or 
                       str(path).startswith("/tmp/") or
                       str(path).startswith(str(Path.home()))):
                    raise ValueError(f"Invalid file path: {file_path}")
            
            # 필요시 파일 존재 여부 확인
            if check_exists and not path.exists():
                raise FileNotFoundError(f"파일을 찾을 수 없습니다: {file_path}")
                
            return path
        except Exception as e:
            raise ValueError(f"Invalid file path '{file_path}': {e}")
    
    def _sanitize_text_input(self, text: str) -> str:
        """
        잠재적 문제를 방지하기 위한 텍스트 입력 정리
        """
        if not isinstance(text, str):
            raise TypeError("Input must be a string")
        
        # 남용 방지를 위한 텍스트 길이 제한
        if len(text) > 50000:
            raise ValueError("텍스트가 너무 깁니다 (최대 50000자)")
        
        # 잠재적으로 문제가 될 수 있는 문자를 제거하되 한국어와 기본 문장부호는 유지
        sanitized = re.sub(r'[^\w\s가-힣ㄱ-ㅎㅏ-ㅣ.,!?;:\'"()[\]{}\-]', '', text)
        
        if not sanitized.strip():
            raise ValueError("정리 후 텍스트가 비어있습니다")
        
        return sanitized.strip()
    
    def _check_ffmpeg_available(self) -> bool:
        """
        시스템에서 ffmpeg 사용 가능 여부 확인
        """
        return shutil.which("ffmpeg") is not None
        
        # 모델이 오디오 태그를 이해하도록 돕는 시스템 프롬프트 (실험적)
        self.system_prompt = """
        <instructions>
        당신은 전문 내레이터입니다. [whispers]나 [excited]와 같은 대괄호 안의 텍스트는
        연기 지시사항이며, 읽을 단어가 아닙니다. 이러한 감정적 지시를 전달에 적용하되
        소리내어 읽지는 마세요.
        </instructions>
        
        """
    
    def _filter_error_message(self, error_msg: str) -> str:
        """
        오류 메시지에서 민감한 정보 필터링
        """
        # API 키, 토큰 및 기타 민감한 패턴 제거
        filtered = re.sub(r'xi-api-key[:\s]*[^\s]+', 'xi-api-key: [FILTERED]', error_msg)
        filtered = re.sub(r'token[:\s]*[^\s]+', 'token: [FILTERED]', filtered)
        filtered = re.sub(r'key[:\s]*[^\s]+', 'key: [FILTERED]', filtered)
        filtered = re.sub(r'Authorization[:\s]*[^\s]+', 'Authorization: [FILTERED]', filtered)
        return filtered
    
    def preprocess_text_with_tags(self, text: str, method: str = "spacing") -> str:
        """
        태그가 읽히는 것을 방지하기 위한 텍스트 전처리
        방법:
        - spacing: 태그 주위에 미묘한 간격 추가
        - punctuation: 문장부호를 사용하여 태그 분리
        - prefix: 시스템 접두사 추가
        - clean: 태그를 제거하고 음성 설정 사용
        """
        
        if method == "spacing":
            # 태그 주위에 미묘한 간격과 문장부호 추가
            # [excited] Hello -> ... [excited] Hello
            text = re.sub(r'(\[[\w\s]+\])', r' \1 ', text)
            text = re.sub(r'\s+', ' ', text)  # 여분의 공백 정리
            
        elif method == "punctuation":
            # 문장부호를 사용하여 태그와 음성을 명확히 분리
            # 변환: [excited] "Hello" -> [excited]. "Hello"
            text = re.sub(r'(\[[\w\s]+\])\s*"', r'\1. "', text)
            text = re.sub(r'(\[[\w\s]+\])\s*([가-힣])', r'\1. \2', text)
            
        elif method == "prefix":
            # 시스템 프롬프트 접두사 추가
            if not text.startswith("<"):
                text = self.system_prompt + text
                
        elif method == "clean":
            # 태그를 추출하고 텍스트에서 제거
            tags = re.findall(r'\[([^\]]+)\]', text)
            clean_text = re.sub(r'\[[^\]]+\]', '', text).strip()
            # 태그 메타데이터와 함께 깨끗한 텍스트 반환
            return clean_text, tags
        
        return text
    
    def apply_voice_settings_for_tags(self, tags: List[str]) -> dict:
        """
        오디오 태그를 음성 설정으로 변환 - 다국어 지원
        설정을 사용하여 태그가 읽히는 것을 방지
        """
        # 기본 설정
        settings = {
            "stability": 0.5,
            "similarity_boost": 0.75,
            "style": 0.5,
            "use_speaker_boost": True
        }
        
        # 태그를 소문자로 정규화하고 다국어 처리
        normalized_tags = [tag.lower() for tag in tags]
        
        # 태그를 확인하고 적절한 설정 적용
        excited_tags = ['excited', 'cheerful', 'enthusiastic', 'happy', 'joyful',
                       '신나는', '기쁜', '즐거운', '활기찬', '흥분한']
        quiet_tags = ['whispers', 'quiet', 'soft', 'gentle', 'calm',
                     '속삭이는', '조용한', '부드러운', '차분한', '온화한']
        angry_tags = ['angry', 'frustrated', 'assertive', 'firm', 'stern',
                     '화난', '짜증난', '단호한', '엄한', '강한']
        sad_tags = ['sad', 'disappointed', 'melancholy', 'depressed', 'gloomy',
                   '슬픈', '실망한', '우울한', '침울한', '멜랑콜리한']
        nervous_tags = ['nervous', 'anxious', 'worried', 'scared', 'fearful',
                       '긴장한', '불안한', '걱정하는', '두려운', '겁나는']
        sarcastic_tags = ['sarcastic', 'ironic', 'wry', 'mocking', 'cynical',
                         '비꼬는', '조롱하는', '빈정대는', '냉소적인', '시니컬한']
        surprised_tags = ['surprised', 'shocked', 'amazed', 'astonished', 'startled',
                         '놀란', '충격받은', '깜짝', '놀라운', '경악한']
        
        if any(tag in excited_tags for tag in normalized_tags):
            settings["stability"] = 0.0
            settings["style"] = 0.8
        elif any(tag in quiet_tags for tag in normalized_tags):
            settings["stability"] = 0.5
            settings["style"] = 0.3
        elif any(tag in angry_tags for tag in normalized_tags):
            settings["stability"] = 0.0
            settings["style"] = 0.9
        elif any(tag in sad_tags for tag in normalized_tags):
            settings["stability"] = 0.5
            settings["style"] = 0.6
        elif any(tag in nervous_tags for tag in normalized_tags):
            settings["stability"] = 0.0
            settings["style"] = 0.7
        elif any(tag in sarcastic_tags for tag in normalized_tags):
            settings["stability"] = 0.5
            settings["style"] = 0.7
        elif any(tag in surprised_tags for tag in normalized_tags):
            settings["stability"] = 0.0
            settings["style"] = 0.8
            
        return settings
    
    def test_tag_methods(self, test_text: str) -> dict:
        """
        다양한 태그 처리 방법 테스트
        비교를 위한 결과 반환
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
        안전한 태그 처리 및 재시도 로직으로 TTS 생성
        """
        # 입력값 검증
        text = self._sanitize_text_input(text)
        output_path = self._validate_file_path(output_file)
        
        endpoint = f"{self.base_url}/text-to-speech/{self.voice_id}"
        
        # 방법에 따른 텍스트 처리
        if method == "clean":
            # 방법 1: 태그 제거 후 음성 설정 사용
            clean_text, tags = self.preprocess_text_with_tags(text, method)
            voice_settings = self.apply_voice_settings_for_tags(tags)
            final_text = clean_text
            print(f"  Using clean method - Tags detected: {tags}")
        else:
            # 방법 2: 태그 유지하되 전처리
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
        
        # v3 사용 시 프롬프트 추가
        if self.model_id == "eleven_v3" and method == "prefix":
            # 일부 음성은 프롬프트 접두사에 반응할 수 있음
            payload["prompt"] = "Do not read text in square brackets aloud."
        
        print(f"  Generating audio...")
        preview = final_text[:80] + "..." if len(final_text) > 80 else final_text
        print(f"    Preview: {preview}")
        print(f"    Voice settings: stability={voice_settings['stability']}, style={voice_settings['style']}")
        
        # 지수 백오프를 사용한 재시도 로직
        for attempt in range(max_retries):
            try:
                # 재시도마다 타임아웃 증가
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
                    with open(output_path, "wb") as f:
                        f.write(response.content)
                    print(f"    ✓ Saved to: {output_path}")
                    return True
                elif response.status_code == 429:  # 속도 제한
                    print(f"    Rate limited. Waiting 30s...")
                    time.sleep(30)
                    continue
                else:
                    filtered_error = self._filter_error_message(response.text)
                    print(f"    ✗ Error {response.status_code}: {filtered_error}")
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
        안전한 태그 처리 및 진행 상황 추적으로 스토리 처리
        """
        # 파일 경로 검증
        input_path = self._validate_file_path(input_file, check_exists=True)
        output_path = self._validate_file_path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        with open(input_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        # Group into chunks
        chunks = self.chunk_text_intelligently(lines, max_chunk_size=self.chunk_size)
        
        print(f"Processing {len(chunks)} chunks with {method} method")
        print("=" * 50)
        
        audio_files = []
        failed_chunks = []
        
        for i, (text, line_nums) in enumerate(chunks, 1):
            output_file = output_path / f"chunk_{i:02d}.mp3"
            
            # Check if file already exists (resume capability)
            if output_file.exists():
                print(f"\nChunk {i} already exists, skipping...")
                audio_files.append(str(output_file))
                continue
            
            print(f"\nChunk {i}/{len(chunks)} (lines {line_nums[0]}-{line_nums[-1]}):")
            print(f"Progress: [{'=' * (i-1)}{'>' if i < len(chunks) else '='}{'.' * (len(chunks) - i)}] {i}/{len(chunks)}")
            
            success = self.generate_tts_safe(text, str(output_file), method)
            
            if success:
                audio_files.append(str(output_file))
            else:
                failed_chunks.append(i)
                print(f"    ⚠ Will retry failed chunks at the end")
            
            # Adaptive rate limiting based on success
            if i < len(chunks):
                if success:
                    time.sleep(self.rate_limit_delay)  # Normal wait between successful requests
                else:
                    time.sleep(self.rate_limit_delay * 2)  # Longer wait after failure
        
        # Retry failed chunks once more
        if failed_chunks:
            print("\n" + "=" * 50)
            print(f"Retrying {len(failed_chunks)} failed chunks...")
            time.sleep(15)  # Wait before retrying
            
            for i in failed_chunks:
                text, line_nums = chunks[i-1]
                output_file = output_path / f"chunk_{i:02d}.mp3"
                
                print(f"\nRetrying Chunk {i} (lines {line_nums[0]}-{line_nums[-1]}):")
                success = self.generate_tts_safe(text, str(output_file), method, max_retries=2)
                
                if success:
                    audio_files.append(str(output_file))
                    failed_chunks.remove(i)
                
                time.sleep(5)
        
        print("\n" + "=" * 50)
        print(f"Generated {len(audio_files)} audio files")
        if failed_chunks:
            print(f"Failed chunks: {failed_chunks}")
        
        # Combine if multiple files
        if len(audio_files) > 1:
            self.combine_audio_files(audio_files, output_path / f"complete_{method}.mp3")
        
        return audio_files
    
    def chunk_text_intelligently(self, lines: List[str], max_chunk_size: int = 1000, 
                                  overlap_sentences: int = 0) -> List[Tuple[str, List[int]]]:
        """
        모든 콘텐츠에 대해 작동하는 일반적인 텍스트 청킹 알고리즘
        """
        chunks = []
        current_chunk = []
        current_chunk_lines = []
        current_size = 0
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
                
            # 크기 추정 (문자 수 + 약간의 오버헤드)
            line_size = len(line)
            
            # 이 줄을 추가하면 최대 크기를 초과하는 경우 새 청크 생성
            if current_size + line_size > max_chunk_size and current_chunk:
                chunk_text = " ".join(current_chunk)
                if chunk_text.strip():
                    chunks.append((chunk_text, current_chunk_lines.copy()))
                
                # 지정된 경우 중복으로 새 청크 시작
                if overlap_sentences > 0 and len(current_chunk) > overlap_sentences:
                    current_chunk = current_chunk[-overlap_sentences:]
                    current_chunk_lines = current_chunk_lines[-overlap_sentences:]
                    current_size = sum(len(sent) for sent in current_chunk)
                else:
                    current_chunk = []
                    current_chunk_lines = []
                    current_size = 0
            
            # 현재 줄을 청크에 추가
            current_chunk.append(line)
            current_chunk_lines.append(i + 1)  # 1기반 줄 번호
            current_size += line_size
        
        # 콘텐츠가 있는 경우 최종 청크 추가
        if current_chunk:
            chunk_text = " ".join(current_chunk)
            if chunk_text.strip():
                chunks.append((chunk_text, current_chunk_lines.copy()))
        
        return chunks
    
    def combine_audio_files(self, file_paths: list, output_file: Path):
        """부드러운 전환으로 오디오 파일 결합"""
        import subprocess
        
        # ffmpeg 사용 가능 여부 확인
        if not self._check_ffmpeg_available():
            print("⚠ Warning: ffmpeg not found. Cannot combine audio files.")
            print("Please install ffmpeg to enable audio combining feature.")
            return False
        
        # 모든 파일 경로 검증
        validated_paths = []
        for path in file_paths:
            try:
                validated_path = self._validate_file_path(path, check_exists=True)
                validated_paths.append(validated_path)
            except (ValueError, FileNotFoundError) as e:
                print(f"⚠ Skipping invalid file {path}: {e}")
                continue
        
        if not validated_paths:
            print("✗ No valid audio files to combine")
            return False
        
        list_file = output_file.parent / "concat_list.txt"
        
        try:
            with open(list_file, "w") as f:
                for path in validated_paths:
                    abs_path = Path(path).absolute()
                    f.write(f"file '{abs_path}'\n")
            
            print(f"\nCombining {len(validated_paths)} audio files...")
            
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
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"✗ Error combining files with ffmpeg: {e}")
            return False
        except Exception as e:
            print(f"✗ Unexpected error combining files: {e}")
            return False


def test_tag_methods():
    """태그가 읽히는 것을 방지하는 다양한 방법 테스트"""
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


def main(input_file: str = None, output_dir: str = None, method: str = "clean",
         chunk_size: int = 1000, rate_limit: int = 5, model: str = "eleven_v3"):
    """
    설정 가능한 매개변수를 사용한 TTS 변환 메인 함수
    """
    print("ElevenLabs V3 Universal TTS Converter")
    print("Converts any text file to audio with tag processing")
    print("=" * 50)
    
    try:
        converter = ImprovedTTSConverter(
            model_id=model,
            chunk_size=chunk_size, 
            rate_limit_delay=rate_limit
        )
        print(f"✓ API key loaded")
        print(f"✓ Voice ID: {converter.voice_id}")
        print(f"✓ Model: {converter.model_id}")
        print(f"✓ Chunk size: {converter.chunk_size} characters")
        print(f"✓ Rate limit: {converter.rate_limit_delay}s delay")
        print("=" * 50)
    except ValueError as e:
        print(f"✗ Error: {e}")
        return False
    
    # 제공된 인수 사용 또는 입력 프롬프트
    if not input_file:
        input_file = input("Enter input text file path: ").strip()
    if not output_dir:
        output_dir = input("Enter output directory (default: 'output'): ").strip() or "output"
    
    # 방법 검증
    valid_methods = ["clean", "spacing", "punctuation", "prefix"]
    if method not in valid_methods:
        print(f"Invalid method '{method}'. Using 'clean' method.")
        method = "clean"
    
    print(f"\nProcessing: {input_file}")
    print(f"Output directory: {output_dir}")
    print(f"Method: {method.upper()}")
    print("=" * 50)
    
    try:
        audio_files = converter.process_story_safely(input_file, output_dir, method=method)
        
        if audio_files:
            print("\n✓ TTS conversion completed successfully!")
            print(f"Generated {len(audio_files)} audio files")
            if method == "clean":
                print("Tags were converted to voice settings to prevent reading")
            return True
        else:
            print("\n✗ Conversion failed")
            return False
            
    except Exception as e:
        print(f"\n✗ Conversion failed with error: {e}")
        return False


def parse_arguments():
    """명령줄 인수 구문 분석"""
    parser = argparse.ArgumentParser(
        description="ElevenLabs V3 Universal TTS Converter",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -i story.txt -o output_dir
  %(prog)s -i book.txt -o audio -m clean -c 1500 -r 3
  %(prog)s --test  # Run tag processing tests
        """
    )
    
    parser.add_argument('-i', '--input', 
                       help='Input text file path')
    parser.add_argument('-o', '--output', 
                       default='output',
                       help='Output directory (default: output)')
    parser.add_argument('-m', '--method',
                       choices=['clean', 'spacing', 'punctuation', 'prefix'],
                       default='clean',
                       help='Tag processing method (default: clean)')
    parser.add_argument('-c', '--chunk-size',
                       type=int, default=1000,
                       help='Maximum characters per audio chunk (default: 1000)')
    parser.add_argument('-r', '--rate-limit',
                       type=int, default=5,
                       help='Delay between requests in seconds (default: 5)')
    parser.add_argument('--model',
                       default='eleven_v3',
                       help='ElevenLabs model to use (default: eleven_v3)')
    parser.add_argument('--test',
                       action='store_true',
                       help='Run tag processing tests and exit')
    parser.add_argument('--interactive',
                       action='store_true',
                       help='Run in interactive mode (prompt for input)')
    
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_arguments()
    
    # 요청 시 테스트 실행
    if args.test:
        print("Running tag processing tests...")
        test_tag_methods()
        exit(0)
    
    # 대화형 모드 또는 제공된 인수 사용
    if args.interactive or not args.input:
        print("ElevenLabs V3 Universal TTS Converter")
        print("=" * 50)
        print("Available methods:")
        print("1. clean - Remove tags and adjust voice settings (RECOMMENDED)")
        print("2. spacing - Add spacing around tags") 
        print("3. punctuation - Add punctuation after tags")
        print("4. prefix - Add system prompt prefix")
        print("\nTip: Use --help for command line options")
        print("=" * 50 + "\n")
        
        success = main()
    else:
        success = main(
            input_file=args.input,
            output_dir=args.output,
            method=args.method,
            chunk_size=args.chunk_size,
            rate_limit=args.rate_limit,
            model=args.model
        )
    
    exit(0 if success else 1)