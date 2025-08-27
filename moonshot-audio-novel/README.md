# Moonshot Audio Novel PWA

핸즈프리 몰입 청취 경험을 제공하는 오디오 웹소설 PWA입니다.

## 설정 가이드

### 1. 환경 변수 설정

`.env.local` 파일에 다음 값들을 설정하세요:

```env
NEXT_PUBLIC_SUPABASE_URL=your_supabase_project_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key

NEXT_PUBLIC_GA4_MEASUREMENT_ID=your_ga4_measurement_id
NEXT_PUBLIC_AMPLITUDE_API_KEY=your_amplitude_api_key
```

### 2. Supabase 설정

1. [Supabase](https://supabase.com)에서 새 프로젝트 생성
2. SQL Editor에서 `supabase/migrations/001_initial_schema.sql` 파일 실행
3. Storage에서 다음 버킷 생성:
   - `audio-files` (오디오 파일용)
   - `cover-images` (커버 이미지용)
4. 각 버킷을 public으로 설정

### 3. 개발 서버 시작

```bash
npm install
npm run dev
```

### 4. 관리자 페이지 사용

`http://localhost:3000/admin`에서 콘텐츠를 업로드할 수 있습니다:

- 시리즈 생성 (제목, 설명, 언어, 커버 이미지)
- 에피소드 업로드 (오디오 파일, 제목, 에피소드 번호)

## 기술 스택

- **Frontend**: Next.js 15 (App Router), TypeScript, Tailwind CSS
- **State Management**: Zustand
- **Database & Storage**: Supabase
- **PWA**: next-pwa
- **Analytics**: Google Analytics 4, Amplitude
- **Internationalization**: 한국어/일본어 지원

## 주요 기능

- 🎵 모바일 웹 오디오 플레이어
- 📱 PWA 지원 (설치 가능, 오프라인 재생)
- 🌏 다국어 지원 (한국어/일본어)
- 📊 사용자 행동 추적 (GA4/Amplitude)
- 📧 이메일 구독 시스템
- 🎧 백그라운드 재생 지원
- 📱 Media Session API 지원

## 프로젝트 구조

```
src/
├── app/                 # Next.js App Router
│   ├── admin/          # 관리자 페이지
│   └── layout.tsx      # 루트 레이아웃
├── components/         # React 컴포넌트
├── lib/
│   ├── api/           # 데이터베이스 API
│   ├── locales/       # i18n 번역 파일
│   ├── types/         # TypeScript 타입 정의
│   ├── analytics.ts   # 분석 도구 설정
│   ├── i18n.ts        # 국제화 유틸리티
│   ├── storage.ts     # Supabase Storage 연동
│   ├── store.ts       # Zustand 상태 관리
│   └── supabase.ts    # Supabase 클라이언트
└── supabase/
    └── migrations/    # 데이터베이스 마이그레이션
```
