'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { Series, Episode } from '@/lib/types/database'
import { Language, useTranslation } from '@/lib/i18n'
import { useLanguageStore } from '@/lib/store'
import { usePlayer } from '@/components/PlayerProvider'
import { trackEvent } from '@/lib/analytics'
import AudioPlayer from './AudioPlayer'

interface SeriesPlayerPageProps {
  series: Series
  episodes: Episode[]
  language: Language
}

export default function SeriesPlayerPage({ 
  series, 
  episodes, 
  language 
}: SeriesPlayerPageProps) {
  const { t } = useTranslation(language)
  const { setLanguage } = useLanguageStore()
  const { 
    playEpisode, 
    currentEpisode, 
    isFullPlayerVisible, 
    showFullPlayer, 
    hideFullPlayer 
  } = usePlayer()

  const [selectedEpisode, setSelectedEpisode] = useState(episodes[0])

  useEffect(() => {
    setLanguage(language)
    
    // Track series page visit
    trackEvent('series_page_visit', {
      series_id: series.id,
      series_title: series.title,
      language,
      episodes_count: episodes.length
    })
  }, [language, series.id, series.title, episodes.length, setLanguage])

  const handleEpisodeSelect = (episode: Episode) => {
    setSelectedEpisode(episode)
    playEpisode(episode, series, episodes)
    
    trackEvent('episode_select', {
      episode_id: episode.id,
      episode_number: episode.episode_number,
      series_id: series.id,
      language
    })
  }

  const handlePlayNow = () => {
    playEpisode(selectedEpisode, series, episodes)
    showFullPlayer()
    
    trackEvent('play_now_click', {
      episode_id: selectedEpisode.id,
      series_id: series.id,
      language
    })
  }

  const formatDuration = (seconds?: number) => {
    if (!seconds) return ''
    const mins = Math.floor(seconds / 60)
    return `${mins}분`
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center h-16">
            <Link 
              href={`/${language}`}
              className="text-blue-600 hover:text-blue-800 flex items-center"
            >
              <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
              </svg>
              {language === 'ko' ? '목록으로' : 'リストに戻る'}
            </Link>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid lg:grid-cols-2 gap-8">
          {/* Left Column - Series Info & Controls */}
          <div className="space-y-6">
            {/* Series Header */}
            <div className="bg-white rounded-lg shadow-md p-6">
              {series.cover_image_url && (
                <div className="aspect-square w-full max-w-sm mx-auto mb-6 rounded-lg overflow-hidden bg-gray-200">
                  <img
                    src={series.cover_image_url}
                    alt={series.title}
                    className="w-full h-full object-cover"
                  />
                </div>
              )}
              
              <h1 className="text-2xl font-bold text-gray-900 mb-2">
                {series.title}
              </h1>
              
              {series.description && (
                <p className="text-gray-600 mb-4">
                  {series.description}
                </p>
              )}
              
              <div className="flex items-center text-sm text-gray-500 mb-6">
                <span>{episodes.length}{t('series.episode')}</span>
                <span className="mx-2">•</span>
                <span>{language === 'ko' ? '한국어' : '日本語'}</span>
              </div>

              {/* Play Now Button */}
              <button
                onClick={handlePlayNow}
                className="w-full bg-blue-600 text-white py-3 px-6 rounded-lg hover:bg-blue-700 transition-colors duration-200 font-semibold text-lg"
              >
                {language === 'ko' ? '지금 듣기' : '今すぐ聞く'}
              </button>
            </div>

            {/* Full Player Modal */}
            {isFullPlayerVisible && currentEpisode && (
              <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4">
                <div className="relative bg-white rounded-lg shadow-xl max-w-md w-full">
                  <button
                    onClick={hideFullPlayer}
                    className="absolute top-4 right-4 text-gray-400 hover:text-gray-600"
                  >
                    <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                  <AudioPlayer
                    episode={currentEpisode}
                    series={series}
                    episodes={episodes}
                  />
                </div>
              </div>
            )}
          </div>

          {/* Right Column - Episode List */}
          <div className="space-y-4">
            <h2 className="text-xl font-bold text-gray-900">
              {language === 'ko' ? '에피소드 목록' : 'エピソードリスト'}
            </h2>
            
            <div className="space-y-2">
              {episodes.map((episode) => (
                <button
                  key={episode.id}
                  onClick={() => handleEpisodeSelect(episode)}
                  className={`w-full text-left p-4 rounded-lg border transition-all duration-200 ${
                    selectedEpisode.id === episode.id
                      ? 'bg-blue-50 border-blue-200'
                      : 'bg-white border-gray-200 hover:bg-gray-50'
                  }`}
                >
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <div className="flex items-center mb-1">
                        <span className="text-sm font-medium text-gray-500 mr-2">
                          {episode.episode_number}{t('series.episode')}
                        </span>
                        {episode.duration && (
                          <span className="text-xs text-gray-400">
                            {formatDuration(episode.duration)}
                          </span>
                        )}
                      </div>
                      <h3 className="font-medium text-gray-900 line-clamp-2">
                        {episode.title}
                      </h3>
                    </div>
                    
                    {selectedEpisode.id === episode.id && (
                      <div className="ml-3 flex-shrink-0">
                        <div className="w-3 h-3 bg-blue-600 rounded-full"></div>
                      </div>
                    )}
                  </div>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}