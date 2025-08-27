import Link from 'next/link'
import { Series } from '@/lib/types/database'
import { Language, useTranslation } from '@/lib/i18n'

interface SeriesCardProps {
  series: Series
  language: Language
  onCTAClick?: () => void
}

export default function SeriesCard({ series, language, onCTAClick }: SeriesCardProps) {
  const { t } = useTranslation(language)

  const handleCTAClick = () => {
    onCTAClick?.()
  }

  return (
    <div className="bg-white rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow duration-200">
      {/* Cover Image */}
      <div className="aspect-[4/3] bg-gray-200">
        {series.cover_image_url ? (
          <img
            src={series.cover_image_url}
            alt={series.title}
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center">
            <svg className="w-12 h-12 text-gray-400" fill="currentColor" viewBox="0 0 24 24">
              <path d="M12 3v10.55c-.59-.34-1.27-.55-2-.55-2.21 0-4 1.79-4 4s1.79 4 4 4 4-1.79 4-4V7h4V3h-6z"/>
            </svg>
          </div>
        )}
      </div>

      {/* Content */}
      <div className="p-4">
        <h3 className="text-lg font-semibold text-gray-900 mb-2 line-clamp-2">
          {series.title}
        </h3>
        
        {series.description && (
          <p className="text-gray-600 text-sm mb-4 line-clamp-3">
            {series.description}
          </p>
        )}

        {/* CTA Button */}
        <Link 
          href={`/${language}/series/${series.id}`}
          onClick={handleCTAClick}
          className="inline-block w-full bg-blue-600 text-white text-center py-2 px-4 rounded-md hover:bg-blue-700 transition-colors duration-200 font-medium"
        >
          {language === 'ko' ? '지금 듣기' : '今すぐ聞く'}
        </Link>
      </div>
    </div>
  )
}