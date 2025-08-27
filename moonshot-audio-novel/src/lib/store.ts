import { create } from 'zustand'

interface AudioState {
  currentTrack: string | null
  isPlaying: boolean
  currentTime: number
  duration: number
  volume: number
  isLoading: boolean
}

interface AudioActions {
  setCurrentTrack: (track: string | null) => void
  setIsPlaying: (playing: boolean) => void
  setCurrentTime: (time: number) => void
  setDuration: (duration: number) => void
  setVolume: (volume: number) => void
  setIsLoading: (loading: boolean) => void
}

interface LanguageState {
  currentLanguage: 'ko' | 'ja'
  setLanguage: (lang: 'ko' | 'ja') => void
}

interface UTMParams {
  utm_source?: string
  utm_medium?: string
  utm_campaign?: string
  utm_term?: string
  utm_content?: string
  [key: string]: string | undefined
}

interface MarketingState {
  utmParams: UTMParams
  setUTMParams: (params: UTMParams) => void
  clearUTMParams: () => void
}

export const useAudioStore = create<AudioState & AudioActions>((set) => ({
  currentTrack: null,
  isPlaying: false,
  currentTime: 0,
  duration: 0,
  volume: 1,
  isLoading: false,
  setCurrentTrack: (track) => set({ currentTrack: track }),
  setIsPlaying: (playing) => set({ isPlaying: playing }),
  setCurrentTime: (time) => set({ currentTime: time }),
  setDuration: (duration) => set({ duration }),
  setVolume: (volume) => set({ volume }),
  setIsLoading: (loading) => set({ isLoading: loading }),
}))

export const useLanguageStore = create<LanguageState>((set) => ({
  currentLanguage: 'ko',
  setLanguage: (lang) => set({ currentLanguage: lang }),
}))

export const useMarketingStore = create<MarketingState>((set) => ({
  utmParams: {},
  setUTMParams: (params) => set({ utmParams: params }),
  clearUTMParams: () => set({ utmParams: {} }),
}))

interface PWAState {
  showInstallPrompt: boolean
  isInstallable: boolean
  isInstalled: boolean
  deferredPrompt: any
  setShowInstallPrompt: (show: boolean) => void
  setIsInstallable: (installable: boolean) => void
  setIsInstalled: (installed: boolean) => void
  setDeferredPrompt: (prompt: any) => void
  dismissInstallPrompt: () => void
}

export const usePWAStore = create<PWAState>((set) => ({
  showInstallPrompt: false,
  isInstallable: false,
  isInstalled: false,
  deferredPrompt: null,
  setShowInstallPrompt: (show) => set({ showInstallPrompt: show }),
  setIsInstallable: (installable) => set({ isInstallable: installable }),
  setIsInstalled: (installed) => set({ isInstalled: installed }),
  setDeferredPrompt: (prompt) => set({ deferredPrompt: prompt }),
  dismissInstallPrompt: () => set({ showInstallPrompt: false, deferredPrompt: null }),
}))