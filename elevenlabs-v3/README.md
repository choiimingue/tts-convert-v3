# ElevenLabs V3 범용 TTS 변환기

모든 텍스트 콘텐츠와 여러 언어를 지원하는 ElevenLabs V3 API를 사용한 안전한 생산급 음성 변환 도구입니다.

## ✨ 주요 기능

- **🌍 범용 텍스트 처리**: 모든 텍스트 콘텐츠, 모든 언어와 호환
- **🔒 보안 설정**: 환경 변수 기반 API 키 및 음성 ID 관리
- **🎭 스마트 오디오 태그 처리**: 텍스트 형식 태그(`[excited]`, `[whispers]`, `[신나는]`)를 음성 설정으로 변환
- **🚀 설정 가능한 매개변수**: 청크 크기, 속도 제한, 모델 선택 커스터마이징
- **🛡️ 강력한 오류 처리**: 재시도 로직, 속도 제한, 필터링된 오류 메시지
- **✅ 입력 검증**: 파일 경로 정리 및 텍스트 입력 검증
- **🎵 오디오 결합**: ffmpeg를 사용한 자동 오디오 파일 결합
- **⏯️ 재개 기능**: 긴 변환 작업 시 이미 처리된 파일 건너뛰기
- **💻 CLI 및 대화형 모드**: 대화형 모드를 지원하는 명령줄 인터페이스

## 🔐 보안 기능

- ✅ 환경 변수 설정 (하드코딩된 비밀 정보 없음)
- ✅ 파일 경로 검증 및 정리
- ✅ 입력 텍스트 검증 및 길이 제한 (50,000자)
- ✅ 오류 메시지 필터링 (민감한 정보 제거)
- ✅ 종속성 확인 (ffmpeg 사용 가능 여부)
- ✅ 연결 풀링 및 시간 초과 처리

## 🚀 빠른 시작

### 1. 설치
```bash
# 저장소 복제 또는 다운로드
pip install requests python-dotenv

# 선택사항: 오디오 결합을 위한 ffmpeg 설치
# macOS: brew install ffmpeg
# Ubuntu: sudo apt install ffmpeg
```

### 2. 설정
```bash
cp .env.example .env
# .env 파일을 ElevenLabs API 키와 음성 ID로 편집
```

### 3. 기본 사용법

**명령줄:**
```bash
# 간단한 변환
python tts_convert_v3.py -i story.txt -o output_dir

# 고급 옵션
python tts_convert_v3.py -i book.txt -o audio -m clean -c 1500 -r 3

# 대화형 모드
python tts_convert_v3.py --interactive

# 태그 처리 테스트
python tts_convert_v3.py --test
```

**Python API:**
```python
from tts_convert_v3 import ImprovedTTSConverter

# 사용자 정의 설정으로 초기화
converter = ImprovedTTSConverter(
    chunk_size=1500,        # 청크당 문자 수
    rate_limit_delay=3,     # 요청 간 지연 시간(초)
    model_id="eleven_v3"    # ElevenLabs 모델
)

# 태그가 있는 단일 텍스트 변환
text = '[excited] "안녕하세요!" 그녀가 말했습니다. [whispers] "비밀이 있어요."'
converter.generate_tts_safe(text, "output.mp3", method="clean")

# 전체 파일 처리
converter.process_story_safely("story.txt", "output_dir/", method="clean")
```

## 🎛️ 명령줄 옵션

```
-i, --input           입력 텍스트 파일 경로
-o, --output          출력 디렉토리 (기본값: output)
-m, --method          태그 처리 방법: clean, spacing, punctuation, prefix
-c, --chunk-size      오디오 청크당 문자 수 (기본값: 1000)
-r, --rate-limit      요청 간 지연 시간(초) (기본값: 5)
--model              ElevenLabs 모델 (기본값: eleven_v3)
--test               태그 처리 테스트 실행
--interactive        대화형 모드
--help               도움말 메시지 표시
```

## 🎭 태그 처리 방법

| 방법 | 설명 | 최적 용도 |
|------|------|----------|
| **clean** ⭐ | 태그 제거하고 음성 설정 적용 | 가장 자연스러운 음성 |
| **spacing** | 태그 주위에 간격 추가 | 태그 컨텍스트 보존 |
| **punctuation** | 태그 뒤에 문장부호 추가 | 명확한 태그 분리 |
| **prefix** | 시스템 프롬프트 접두사 사용 | 모델 수준 지시사항 |

## 🌍 지원 언어

태그 시스템은 여러 언어를 지원합니다:

**English**: `[excited]`, `[whispers]`, `[angry]`, `[sad]`, `[nervous]`, `[surprised]`

**한국어**: `[신나는]`, `[속삭이는]`, `[화난]`, `[슬픈]`, `[긴장한]`, `[놀란]`

*태그 처리 시스템에 더 많은 언어를 쉽게 추가할 수 있습니다*

## 📁 파일 구조

```
elevenlabs-v3/
├── tts_convert_v3.py      # 메인 변환기 스크립트
├── .env.example           # 설정 템플릿
├── README.md              # 이 문서
└── .gitignore             # Git 무시 규칙
```

## 🔧 설정

### 환경 변수 (.env)
```bash
# 필수
ELEVENLABS_API_KEY=your_api_key_here
ELEVENLABS_VOICE_ID=your_voice_id_here
```

### ElevenLabs 자격 증명 얻기
1. **API 키**: https://elevenlabs.io/app/speech-synthesis/voices
2. **음성 ID**: ElevenLabs 대시보드의 음성 섹션에서 확인

## 🛠️ 고급 사용법

### 사용자 정의 태그 처리
```python
# 사용자 정의 감정 태그 추가
converter = ImprovedTTSConverter()

# 시스템이 자동으로 감정 태그를 인식하고 조정:
# - stability (0.0 = 창의적, 0.5 = 균형)
# - style (0.0 = 중립, 1.0 = 표현력 있음)
# - similarity_boost (음성 일관성)
```

### 일괄 처리
```python
import os
from pathlib import Path

converter = ImprovedTTSConverter(chunk_size=800, rate_limit_delay=3)

# 여러 파일 처리
for txt_file in Path("input_texts").glob("*.txt"):
    output_dir = f"audio_output/{txt_file.stem}"
    converter.process_story_safely(str(txt_file), output_dir)
```

## 🔍 오류 처리

변환기는 포괄적인 오류 처리를 포함합니다:

- **API 오류**: 필터링된 오류 메시지 (민감한 정보 제거)
- **속도 제한**: 지수 백오프를 통한 자동 재시도
- **네트워크 문제**: 연결 시간 초과 및 재시도 로직
- **파일 오류**: 경로 검증 및 존재 확인
- **입력 검증**: 텍스트 정리 및 길이 제한

---

**⚡ 프로 팁:**
- 가장 자연스러운 음성을 위해 `clean` 방법 사용
- 콘텐츠에 따라 `chunk_size` 조정 (대화는 짧게, 내레이션은 길게)
- 더 빠른 처리를 위해 `rate_limit_delay` 낮추기 (단, API 제한 준수)
- 긴 변환 전에 `--test` 플래그로 태그 처리 테스트