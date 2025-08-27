'use client'

import { useEffect } from 'react'
import { Series } from '@/lib/types/database'
import { Language, useTranslation } from '@/lib/i18n'
import { useLanguageStore, useMarketingStore } from '@/lib/store'
import { trackEvent } from '@/lib/analytics'
import SeriesCard from './SeriesCard'

interface LandingPageProps {
  series: Series[]
  language: Language
  utmParams: { [key: string]: string | string[] | undefined }
}

export default function LandingPage({ series, language, utmParams }: LandingPageProps) {
  const { t } = useTranslation(language)
  const { setLanguage } = useLanguageStore()
  const { setUTMParams } = useMarketingStore()

  // Set language and UTM parameters on mount
  useEffect(() => {
    setLanguage(language)
    
    // Process UTM parameters
    const processedUTMParams = Object.keys(utmParams).reduce((acc, key) => {
      const value = utmParams[key]
      if (typeof value === 'string' && key.startsWith('utm_')) {
        acc[key] = value
      }
      return acc
    }, {} as { [key: string]: string })

    if (Object.keys(processedUTMParams).length > 0) {
      setUTMParams(processedUTMParams)
      
      // Track landing page visit with UTM parameters
      trackEvent('landing_page_visit', {
        language,
        ...processedUTMParams
      })
    } else {
      // Track landing page visit without UTM
      trackEvent('landing_page_visit', {
        language,
        traffic_source: 'direct'
      })
    }
  }, [language, utmParams, setLanguage, setUTMParams])

  const handleSeriesCTAClick = (seriesId: string) => {
    trackEvent('series_cta_click', {
      series_id: seriesId,
      language,
      utm_source: utmParams.utm_source || 'direct',
      utm_campaign: utmParams.utm_campaign
    })
  }

  const handleLanguageSwitch = (newLanguage: Language) => {
    trackEvent('language_switch', {
      from_language: language,
      to_language: newLanguage
    })
    
    // Navigate to the new language page
    window.location.href = `/${newLanguage}`
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <h1 className="text-xl font-bold text-gray-900">
                Moonshot Audio Novel
              </h1>
            </div>
            
            {/* Language Switcher */}
            <div className="flex space-x-2">
              <button
                onClick={() => handleLanguageSwitch('ko')}
                className={`px-3 py-1 rounded-md text-sm font-medium ${
                  language === 'ko' 
                    ? 'bg-blue-600 text-white' 
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                한국어
              </button>
              <button
                onClick={() => handleLanguageSwitch('ja')}
                className={`px-3 py-1 rounded-md text-sm font-medium ${
                  language === 'ja' 
                    ? 'bg-blue-600 text-white' 
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                日本語
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="bg-gradient-to-b from-blue-50 to-white py-12 sm:py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
              {language === 'ko' ? '핸즈프리 몰입 청취 경험' : 'ハンズフリー没入リスニング体験'}
            </h2>
            <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
              {language === 'ko' 
                ? '이동 중에도 끊이지 않는 오디오 웹소설의 세계로 빠져보세요. 고품질 성우 녹음으로 전해지는 생생한 이야기를 경험하세요.'
                : '移動中でも途切れることのないオーディオウェブ小説の世界に浸りましょう。高品質声優録音で届けられる生き生きとした物語を体験してください。'
              }
            </p>
          </div>
        </div>
      </section>

      {/* Series Grid */}
      <section className="py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h3 className="text-2xl font-bold text-gray-900 mb-8">
            {language === 'ko' ? '추천 시리즈' : 'おすすめシリーズ'}
          </h3>
          
          {series.length === 0 ? (
            <div className="text-center py-12">
              <div className="text-gray-500">
                <svg className="mx-auto h-12 w-12 text-gray-400 mb-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19V6l12-3v13M9 19c0 1.105-.895 2-2 2s-2-.895-2-2 .895-2 2-2 2 .895 2 2zm12-3c0 1.105-.895 2-2 2s-2-.895-2-2 .895-2 2-2 2 .895 2 2zM9 10l12-3" />
                </svg>
                <p className="text-lg">
                  {language === 'ko' 
                    ? '아직 시리즈가 준비되지 않았습니다. 곧 만나요!' 
                    : 'シリーズがまだ準備されていません。お楽しみに！'
                  }
                </p>
              </div>
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
              {series.map((item) => (
                <SeriesCard
                  key={item.id}
                  series={item}
                  language={language}
                  onCTAClick={() => handleSeriesCTAClick(item.id)}
                />
              ))}
            </div>
          )}
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <p className="text-gray-500 text-sm">
              © 2024 Moonshot Audio Novel. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  )
}