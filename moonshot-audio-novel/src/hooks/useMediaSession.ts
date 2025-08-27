'use client'

import { useEffect } from 'react'
import { Episode, Series } from '@/lib/types/database'

interface UseMediaSessionProps {
  episode?: Episode | null
  series?: Series | null
  isPlaying: boolean
  onPlay: () => void
  onPause: () => void
  onSeekBackward?: () => void
  onSeekForward?: () => void
  onPreviousTrack?: () => void
  onNextTrack?: () => void
}

export function useMediaSession({
  episode,
  series,
  isPlaying,
  onPlay,
  onPause,
  onSeekBackward,
  onSeekForward,
  onPreviousTrack,
  onNextTrack
}: UseMediaSessionProps) {
  useEffect(() => {
    if (!('mediaSession' in navigator)) {
      return
    }

    // Set metadata
    if (episode && series) {
      navigator.mediaSession.metadata = new MediaMetadata({
        title: episode.title,
        artist: series.title,
        album: '에피소드 ' + episode.episode_number,
        artwork: series.cover_image_url ? [
          {
            src: series.cover_image_url,
            sizes: '512x512',
            type: 'image/png'
          }
        ] : []
      })
    }

    // Set playback state
    navigator.mediaSession.playbackState = isPlaying ? 'playing' : 'paused'

    // Set action handlers
    navigator.mediaSession.setActionHandler('play', onPlay)
    navigator.mediaSession.setActionHandler('pause', onPause)
    
    if (onSeekBackward) {
      navigator.mediaSession.setActionHandler('seekbackward', (details) => {
        onSeekBackward()
      })
    }
    
    if (onSeekForward) {
      navigator.mediaSession.setActionHandler('seekforward', (details) => {
        onSeekForward()
      })
    }
    
    if (onPreviousTrack) {
      navigator.mediaSession.setActionHandler('previoustrack', onPreviousTrack)
    }
    
    if (onNextTrack) {
      navigator.mediaSession.setActionHandler('nexttrack', onNextTrack)
    }

    // Cleanup function
    return () => {
      if ('mediaSession' in navigator) {
        navigator.mediaSession.setActionHandler('play', null)
        navigator.mediaSession.setActionHandler('pause', null)
        navigator.mediaSession.setActionHandler('seekbackward', null)
        navigator.mediaSession.setActionHandler('seekforward', null)
        navigator.mediaSession.setActionHandler('previoustrack', null)
        navigator.mediaSession.setActionHandler('nexttrack', null)
      }
    }
  }, [
    episode,
    series,
    isPlaying,
    onPlay,
    onPause,
    onSeekBackward,
    onSeekForward,
    onPreviousTrack,
    onNextTrack
  ])

  // Update position state
  useEffect(() => {
    if (!('mediaSession' in navigator) || !episode) {
      return
    }

    const updatePositionState = (currentTime: number, duration: number) => {
      if ('setPositionState' in navigator.mediaSession) {
        try {
          navigator.mediaSession.setPositionState({
            duration: duration || 0,
            playbackRate: 1.0,
            position: currentTime || 0
          })
        } catch (error) {
          console.warn('Failed to set position state:', error)
        }
      }
    }

    // We'll update this from the audio player component
    return () => {
      // Cleanup if needed
    }
  }, [episode])

  // Helper function to update position (to be called from audio player)
  const updatePositionState = (currentTime: number, duration: number) => {
    if ('mediaSession' in navigator && 'setPositionState' in navigator.mediaSession) {
      try {
        navigator.mediaSession.setPositionState({
          duration: duration || 0,
          playbackRate: 1.0,
          position: currentTime || 0
        })
      } catch (error) {
        console.warn('Failed to set position state:', error)
      }
    }
  }

  return {
    updatePositionState
  }
}