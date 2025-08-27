import { notFound } from 'next/navigation'
import { getSeriesById, getEpisodesBySeriesId } from '@/lib/api/database'
import { Language } from '@/lib/i18n'
import SeriesPlayerPage from '@/components/SeriesPlayerPage'

interface PageProps {
  params: Promise<{ locale: string; seriesId: string }>
}

export default async function SeriesPage({ params }: PageProps) {
  const { locale, seriesId } = await params
  
  // Validate locale
  if (locale !== 'ko' && locale !== 'ja') {
    notFound()
  }

  const language = locale as Language
  
  // Fetch series and episodes data
  const [series, episodes] = await Promise.all([
    getSeriesById(seriesId),
    getEpisodesBySeriesId(seriesId)
  ])

  if (!series || series.language !== language) {
    notFound()
  }

  if (episodes.length === 0) {
    notFound()
  }

  return (
    <SeriesPlayerPage
      series={series}
      episodes={episodes}
      language={language}
    />
  )
}