'use client'

import { useRef, useEffect, useCallback } from 'react'
import { useAudioStore } from '@/lib/store'
import { Episode } from '@/lib/types/database'
import { trackEvent } from '@/lib/analytics'

interface UseAudioPlayerProps {
  episode?: Episode | null
  onEpisodeEnd?: () => void
}

export function useAudioPlayer({ episode, onEpisodeEnd }: UseAudioPlayerProps = {}) {
  const audioRef = useRef<HTMLAudioElement | null>(null)
  const progressIntervalRef = useRef<NodeJS.Timeout | null>(null)
  
  const {
    currentTrack,
    isPlaying,
    currentTime,
    duration,
    volume,
    isLoading,
    setCurrentTrack,
    setIsPlaying,
    setCurrentTime,
    setDuration,
    setVolume,
    setIsLoading
  } = useAudioStore()

  // Initialize audio element
  useEffect(() => {
    if (!audioRef.current) {
      audioRef.current = new Audio()
      audioRef.current.preload = 'metadata'
    }

    const audio = audioRef.current

    const handleLoadStart = () => setIsLoading(true)
    const handleCanPlay = () => setIsLoading(false)
    const handleLoadedMetadata = () => {
      setDuration(audio.duration)
      setIsLoading(false)
    }
    const handleTimeUpdate = () => setCurrentTime(audio.currentTime)
    const handleEnded = () => {
      setIsPlaying(false)
      setCurrentTime(0)
      trackEvent('episode_completed', {
        episode_id: episode?.id,
        episode_title: episode?.title,
        series_id: episode?.series_id,
        duration: duration
      })
      onEpisodeEnd?.()
    }
    const handleError = () => {
      setIsLoading(false)
      setIsPlaying(false)
      console.error('Audio playback error')
    }

    audio.addEventListener('loadstart', handleLoadStart)
    audio.addEventListener('canplay', handleCanPlay)
    audio.addEventListener('loadedmetadata', handleLoadedMetadata)
    audio.addEventListener('timeupdate', handleTimeUpdate)
    audio.addEventListener('ended', handleEnded)
    audio.addEventListener('error', handleError)

    return () => {
      audio.removeEventListener('loadstart', handleLoadStart)
      audio.removeEventListener('canplay', handleCanPlay)
      audio.removeEventListener('loadedmetadata', handleLoadedMetadata)
      audio.removeEventListener('timeupdate', handleTimeUpdate)
      audio.removeEventListener('ended', handleEnded)
      audio.removeEventListener('error', handleError)
    }
  }, [episode?.id, duration, onEpisodeEnd, setCurrentTime, setDuration, setIsLoading, setIsPlaying])

  // Load episode
  const loadEpisode = useCallback((episode: Episode) => {
    if (!audioRef.current || !episode.audio_file_url) return

    const audio = audioRef.current
    
    if (currentTrack !== episode.id) {
      audio.src = episode.audio_file_url
      setCurrentTrack(episode.id)
      setCurrentTime(0)
      setIsPlaying(false)
      
      trackEvent('episode_loaded', {
        episode_id: episode.id,
        episode_title: episode.title,
        series_id: episode.series_id
      })
    }
  }, [currentTrack, setCurrentTime, setCurrentTrack, setIsPlaying])

  // Play/pause controls
  const play = useCallback(async () => {
    if (!audioRef.current) return

    try {
      await audioRef.current.play()
      setIsPlaying(true)
      
      trackEvent('episode_play', {
        episode_id: episode?.id,
        episode_title: episode?.title,
        series_id: episode?.series_id,
        current_time: currentTime
      })
      
      // Start progress tracking
      if (progressIntervalRef.current) {
        clearInterval(progressIntervalRef.current)
      }
      
      progressIntervalRef.current = setInterval(() => {
        if (audioRef.current && !audioRef.current.paused) {
          trackEvent('playback_progress', {
            episode_id: episode?.id,
            current_time: audioRef.current.currentTime,
            duration: audioRef.current.duration,
            progress_percent: Math.round((audioRef.current.currentTime / audioRef.current.duration) * 100)
          })
        }
      }, 30000) // Track every 30 seconds
      
    } catch (error) {
      console.error('Error playing audio:', error)
      setIsPlaying(false)
    }
  }, [currentTime, episode?.id, episode?.series_id, episode?.title, setIsPlaying])

  const pause = useCallback(() => {
    if (!audioRef.current) return

    audioRef.current.pause()
    setIsPlaying(false)
    
    if (progressIntervalRef.current) {
      clearInterval(progressIntervalRef.current)
      progressIntervalRef.current = null
    }
    
    trackEvent('episode_pause', {
      episode_id: episode?.id,
      episode_title: episode?.title,
      series_id: episode?.series_id,
      current_time: currentTime
    })
  }, [currentTime, episode?.id, episode?.series_id, episode?.title, setIsPlaying])

  const togglePlayPause = useCallback(() => {
    if (isPlaying) {
      pause()
    } else {
      play()
    }
  }, [isPlaying, pause, play])

  // Seek control
  const seekTo = useCallback((time: number) => {
    if (!audioRef.current) return

    audioRef.current.currentTime = time
    setCurrentTime(time)
    
    trackEvent('episode_seek', {
      episode_id: episode?.id,
      from_time: currentTime,
      to_time: time
    })
  }, [currentTime, episode?.id, setCurrentTime])

  // Volume control
  const setAudioVolume = useCallback((vol: number) => {
    if (!audioRef.current) return

    const clampedVolume = Math.max(0, Math.min(1, vol))
    audioRef.current.volume = clampedVolume
    setVolume(clampedVolume)
  }, [setVolume])

  // Cleanup
  useEffect(() => {
    return () => {
      if (progressIntervalRef.current) {
        clearInterval(progressIntervalRef.current)
      }
    }
  }, [])

  // Format time helper
  const formatTime = useCallback((seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }, [])

  return {
    audioRef,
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
    setVolume: setAudioVolume,
    formatTime
  }
}