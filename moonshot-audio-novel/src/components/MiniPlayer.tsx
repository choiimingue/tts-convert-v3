'use client'

import { Episode, Series } from '@/lib/types/database'
import { useAudioStore } from '@/lib/store'
import { useLanguageStore } from '@/lib/store'
import { useTranslation } from '@/lib/i18n'

interface MiniPlayerProps {
  episode?: Episode | null
  series?: Series | null
  isPlaying: boolean
  currentTime: number
  duration: number
  onTogglePlayPause: () => void
  onExpand?: () => void
}

export default function MiniPlayer({
  episode,
  series,
  isPlaying,
  currentTime,
  duration,
  onTogglePlayPause,
  onExpand
}: MiniPlayerProps) {
  const { currentLanguage } = useLanguageStore()
  const { t } = useTranslation(currentLanguage)

  if (!episode || !series) {
    return null
  }

  const progressPercentage = duration > 0 ? (currentTime / duration) * 100 : 0

  return (
    <div className="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 shadow-lg z-50">
      {/* Progress bar */}
      <div className="h-1 bg-gray-200">
        <div
          className="h-1 bg-blue-600 transition-all duration-100"
          style={{ width: `${progressPercentage}%` }}
        />
      </div>

      <div className="flex items-center p-3 space-x-3">
        {/* Cover Image */}
        <div
          className="w-12 h-12 rounded-lg overflow-hidden bg-gray-200 flex-shrink-0 cursor-pointer"
          onClick={onExpand}
        >
          {series.cover_image_url ? (
            <img
              src={series.cover_image_url}
              alt={series.title}
              className="w-full h-full object-cover"
            />
          ) : (
            <div className="w-full h-full bg-gray-300 flex items-center justify-center">
              <svg className="w-6 h-6 text-gray-500" fill="currentColor" viewBox="0 0 24 24">
                <path d="M12 3v10.55c-.59-.34-1.27-.55-2-.55-2.21 0-4 1.79-4 4s1.79 4 4 4 4-1.79 4-4V7h4V3h-6z"/>
              </svg>
            </div>
          )}
        </div>

        {/* Episode Info */}
        <div className="flex-1 min-w-0 cursor-pointer" onClick={onExpand}>
          <h4 className="text-sm font-medium text-gray-900 truncate">
            {episode.title}
          </h4>
          <p className="text-xs text-gray-600 truncate">
            {series.title} • {t('series.episode')} {episode.episode_number}
          </p>
        </div>

        {/* Play/Pause Button */}
        <button
          onClick={onTogglePlayPause}
          className="p-2 bg-blue-600 text-white rounded-full hover:bg-blue-700 flex-shrink-0"
        >
          {isPlaying ? (
            <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
              <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>
            </svg>
          ) : (
            <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
              <path d="M8 5v14l11-7z"/>
            </svg>
          )}
        </button>
      </div>
    </div>
  )
}