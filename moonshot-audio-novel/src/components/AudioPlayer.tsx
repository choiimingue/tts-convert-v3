'use client'

import { useEffect, useState, useCallback } from 'react'
import { Episode, Series } from '@/lib/types/database'
import { useAudioPlayer } from '@/hooks/useAudioPlayer'
import { useMediaSession } from '@/hooks/useMediaSession'
import { useLanguageStore } from '@/lib/store'
import { useTranslation } from '@/lib/i18n'

interface AudioPlayerProps {
  episode: Episode
  series: Series
  episodes: Episode[]
  onEpisodeChange?: (episode: Episode) => void
}

export default function AudioPlayer({ 
  episode, 
  series, 
  episodes, 
  onEpisodeChange 
}: AudioPlayerProps) {
  const { currentLanguage } = useLanguageStore()
  const { t } = useTranslation(currentLanguage)
  
  const [currentEpisode, setCurrentEpisode] = useState(episode)
  
  const handleEpisodeEnd = useCallback(() => {
    const currentIndex = episodes.findIndex(ep => ep.id === currentEpisode.id)
    const nextEpisode = episodes[currentIndex + 1]
    
    if (nextEpisode) {
      setCurrentEpisode(nextEpisode)
      onEpisodeChange?.(nextEpisode)
    }
  }, [currentEpisode.id, episodes, onEpisodeChange])

  const {
    isPlaying,
    currentTime,
    duration,
    volume,
    isLoading,
    loadEpisode,
    play,
    pause,
    togglePlayPause,
    seekTo,
    setVolume,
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
    const currentIndex = episodes.findIndex(ep => ep.id === currentEpisode.id)
    const prevEpisode = episodes[currentIndex - 1]
    
    if (prevEpisode) {
      setCurrentEpisode(prevEpisode)
      onEpisodeChange?.(prevEpisode)
    }
  }, [currentEpisode.id, episodes, onEpisodeChange])

  const handleNextTrack = useCallback(() => {
    const currentIndex = episodes.findIndex(ep => ep.id === currentEpisode.id)
    const nextEpisode = episodes[currentIndex + 1]
    
    if (nextEpisode) {
      setCurrentEpisode(nextEpisode)
      onEpisodeChange?.(nextEpisode)
    }
  }, [currentEpisode.id, episodes, onEpisodeChange])

  const { updatePositionState } = useMediaSession({
    episode: currentEpisode,
    series,
    isPlaying,
    onPlay: play,
    onPause: pause,
    onSeekBackward: handleSeekBackward,
    onSeekForward: handleSeekForward,
    onPreviousTrack: handlePreviousTrack,
    onNextTrack: handleNextTrack
  })

  // Load episode when it changes
  useEffect(() => {
    if (currentEpisode) {
      loadEpisode(currentEpisode)
    }
  }, [currentEpisode, loadEpisode])

  // Update position state for MediaSession
  useEffect(() => {
    updatePositionState(currentTime, duration)
  }, [currentTime, duration, updatePositionState])

  // Update episode when prop changes
  useEffect(() => {
    if (episode.id !== currentEpisode.id) {
      setCurrentEpisode(episode)
    }
  }, [episode.id, currentEpisode.id])

  const handleProgressClick = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect()
    const x = e.clientX - rect.left
    const percentage = x / rect.width
    const newTime = percentage * duration
    seekTo(newTime)
  }

  const progressPercentage = duration > 0 ? (currentTime / duration) * 100 : 0

  const currentIndex = episodes.findIndex(ep => ep.id === currentEpisode.id)
  const hasPrevious = currentIndex > 0
  const hasNext = currentIndex < episodes.length - 1

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 max-w-md mx-auto">
      {/* Cover Image */}
      {series.cover_image_url && (
        <div className="aspect-square mb-6 rounded-lg overflow-hidden bg-gray-200">
          <img
            src={series.cover_image_url}
            alt={series.title}
            className="w-full h-full object-cover"
          />
        </div>
      )}

      {/* Episode Info */}
      <div className="mb-6 text-center">
        <h2 className="text-lg font-semibold text-gray-900 mb-1">
          {currentEpisode.title}
        </h2>
        <p className="text-gray-600 text-sm">
          {series.title} • {t('series.episode')} {currentEpisode.episode_number}
        </p>
      </div>

      {/* Progress Bar */}
      <div className="mb-6">
        <div
          className="bg-gray-200 rounded-full h-2 cursor-pointer"
          onClick={handleProgressClick}
        >
          <div
            className="bg-blue-600 h-2 rounded-full transition-all duration-100"
            style={{ width: `${progressPercentage}%` }}
          />
        </div>
        <div className="flex justify-between text-xs text-gray-500 mt-2">
          <span>{formatTime(currentTime)}</span>
          <span>{formatTime(duration)}</span>
        </div>
      </div>

      {/* Controls */}
      <div className="flex items-center justify-center space-x-6 mb-6">
        {/* Previous */}
        <button
          onClick={handlePreviousTrack}
          disabled={!hasPrevious}
          className="p-2 rounded-full hover:bg-gray-100 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
            <path d="M6 6h2v12H6zm3.5 6l8.5 6V6z"/>
          </svg>
        </button>

        {/* Seek Backward */}
        <button
          onClick={handleSeekBackward}
          className="p-2 rounded-full hover:bg-gray-100"
        >
          <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
            <path d="M11.5,12L20,18V6M11,18V6L2.5,12L11,18Z"/>
          </svg>
        </button>

        {/* Play/Pause */}
        <button
          onClick={togglePlayPause}
          disabled={isLoading}
          className="p-4 bg-blue-600 text-white rounded-full hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isLoading ? (
            <svg className="w-8 h-8 animate-spin" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"/>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"/>
            </svg>
          ) : isPlaying ? (
            <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 24 24">
              <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>
            </svg>
          ) : (
            <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 24 24">
              <path d="M8 5v14l11-7z"/>
            </svg>
          )}
        </button>

        {/* Seek Forward */}
        <button
          onClick={handleSeekForward}
          className="p-2 rounded-full hover:bg-gray-100"
        >
          <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
            <path d="M13,6V18L21.5,12M4,18L12.5,12L4,6V18Z"/>
          </svg>
        </button>

        {/* Next */}
        <button
          onClick={handleNextTrack}
          disabled={!hasNext}
          className="p-2 rounded-full hover:bg-gray-100 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
            <path d="M16 18h2V6h-2v12zM6 18l8.5-6L6 6v12z"/>
          </svg>
        </button>
      </div>

      {/* Volume Control */}
      <div className="flex items-center space-x-2">
        <svg className="w-4 h-4 text-gray-600" fill="currentColor" viewBox="0 0 24 24">
          <path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02zM14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.85-5 6.71v2.06c4.01-.91 7-4.49 7-8.77s-2.99-7.86-7-8.77z"/>
        </svg>
        <input
          type="range"
          min="0"
          max="1"
          step="0.01"
          value={volume}
          onChange={(e) => setVolume(parseFloat(e.target.value))}
          className="flex-1 h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
        />
      </div>
    </div>
  )
}