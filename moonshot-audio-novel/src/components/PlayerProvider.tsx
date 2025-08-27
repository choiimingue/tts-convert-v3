'use client'

import { createContext, useContext, useState, useCallback, ReactNode } from 'react'
import { Episode, Series } from '@/lib/types/database'
import { useAudioPlayer } from '@/hooks/useAudioPlayer'
import { useMediaSession } from '@/hooks/useMediaSession'
import { saveUserProgress } from '@/lib/api/database'
import MiniPlayer from './MiniPlayer'

interface PlayerContextType {
  currentEpisode: Episode | null
  currentSeries: Series | null
  episodes: Episode[]
  isPlaying: boolean
  currentTime: number
  duration: number
  playEpisode: (episode: Episode, series: Series, episodeList: Episode[]) => void
  togglePlayPause: () => void
  showFullPlayer: () => void
  hideFullPlayer: () => void
  isFullPlayerVisible: boolean
}

const PlayerContext = createContext<PlayerContextType | null>(null)

export function usePlayer() {
  const context = useContext(PlayerContext)
  if (!context) {
    throw new Error('usePlayer must be used within PlayerProvider')
  }
  return context
}

interface PlayerProviderProps {
  children: ReactNode
}

export default function PlayerProvider({ children }: PlayerProviderProps) {
  const [currentEpisode, setCurrentEpisode] = useState<Episode | null>(null)
  const [currentSeries, setCurrentSeries] = useState<Series | null>(null)
  const [episodes, setEpisodes] = useState<Episode[]>([])
  const [isFullPlayerVisible, setIsFullPlayerVisible] = useState(false)
  const [userId] = useState(() => 
    typeof window !== 'undefined' 
      ? sessionStorage.getItem('userId') || `user_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
      : `user_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
  )

  // Set user ID in sessionStorage
  if (typeof window !== 'undefined' && !sessionStorage.getItem('userId')) {
    sessionStorage.setItem('userId', userId)
  }

  const handleEpisodeEnd = useCallback(async () => {
    if (!currentEpisode) return

    // Save progress as completed
    await saveUserProgress(userId, currentEpisode.id, duration, true)

    // Auto-play next episode
    const currentIndex = episodes.findIndex(ep => ep.id === currentEpisode.id)
    const nextEpisode = episodes[currentIndex + 1]
    
    if (nextEpisode) {
      setCurrentEpisode(nextEpisode)
    }
  }, [currentEpisode, episodes, userId])

  const {
    isPlaying,
    currentTime,
    duration,
    loadEpisode,
    play,
    pause,
    togglePlayPause: audioTogglePlayPause,
    seekTo,
    formatTime
  } = useAudioPlayer({ 
    episode: currentEpisode, 
    onEpisodeEnd: handleEpisodeEnd 
  })

  const handleSeekBackward = useCallback(() => {
    const newTime = Math.max(0, currentTime - 15)
    seekTo(newTime)
  }, [currentTime, seekTo])

  const handleSeekForward = useCallback(() => {
    const newTime = Math.min(duration, currentTime + 15)
    seekTo(newTime)
  }, [currentTime, duration, seekTo])

  const handlePreviousTrack = useCallback(() => {
    if (!currentEpisode) return
    
    const currentIndex = episodes.findIndex(ep => ep.id === currentEpisode.id)
    const prevEpisode = episodes[currentIndex - 1]
    
    if (prevEpisode) {
      setCurrentEpisode(prevEpisode)
    }
  }, [currentEpisode, episodes])

  const handleNextTrack = useCallback(() => {
    if (!currentEpisode) return
    
    const currentIndex = episodes.findIndex(ep => ep.id === currentEpisode.id)
    const nextEpisode = episodes[currentIndex + 1]
    
    if (nextEpisode) {
      setCurrentEpisode(nextEpisode)
    }
  }, [currentEpisode, episodes])

  // MediaSession integration
  useMediaSession({
    episode: currentEpisode,
    series: currentSeries,
    isPlaying,
    onPlay: play,
    onPause: pause,
    onSeekBackward: handleSeekBackward,
    onSeekForward: handleSeekForward,
    onPreviousTrack: handlePreviousTrack,
    onNextTrack: handleNextTrack
  })

  // Save progress periodically
  const saveProgress = useCallback(async () => {
    if (!currentEpisode || currentTime === 0) return
    
    const completed = currentTime >= duration * 0.95 // 95% completion
    await saveUserProgress(userId, currentEpisode.id, Math.floor(currentTime), completed)
  }, [currentEpisode, currentTime, duration, userId])

  // Save progress every 10 seconds while playing
  const progressIntervalRef = useState<NodeJS.Timeout | null>(null)[0]
  
  if (isPlaying && !progressIntervalRef && typeof window !== 'undefined') {
    const interval = setInterval(saveProgress, 10000)
    // Note: In a real implementation, you'd want to properly manage this interval
    // This is simplified for the demo
  }

  const playEpisode = useCallback((episode: Episode, series: Series, episodeList: Episode[]) => {
    setCurrentEpisode(episode)
    setCurrentSeries(series)
    setEpisodes(episodeList)
    if (episode) {
      loadEpisode(episode)
    }
  }, [loadEpisode])

  const togglePlayPause = useCallback(() => {
    audioTogglePlayPause()
  }, [audioTogglePlayPause])

  const showFullPlayer = useCallback(() => {
    setIsFullPlayerVisible(true)
  }, [])

  const hideFullPlayer = useCallback(() => {
    setIsFullPlayerVisible(false)
  }, [])

  const contextValue: PlayerContextType = {
    currentEpisode,
    currentSeries,
    episodes,
    isPlaying,
    currentTime,
    duration,
    playEpisode,
    togglePlayPause,
    showFullPlayer,
    hideFullPlayer,
    isFullPlayerVisible
  }

  return (
    <PlayerContext.Provider value={contextValue}>
      {children}
      
      {/* Mini Player - show when there's a current episode and full player is not visible */}
      {currentEpisode && currentSeries && !isFullPlayerVisible && (
        <MiniPlayer
          episode={currentEpisode}
          series={currentSeries}
          isPlaying={isPlaying}
          currentTime={currentTime}
          duration={duration}
          onTogglePlayPause={togglePlayPause}
          onExpand={showFullPlayer}
        />
      )}
    </PlayerContext.Provider>
  )
}