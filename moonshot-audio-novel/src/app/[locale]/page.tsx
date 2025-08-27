import { notFound } from 'next/navigation'
import { getSeries } from '@/lib/api/database'
import { Language } from '@/lib/i18n'
import LandingPage from '@/components/LandingPage'

interface PageProps {
  params: Promise<{ locale: string }>
  searchParams: Promise<{ [key: string]: string | string[] | undefined }>
}

export default async function LocalePage({ 
  params, 
  searchParams 
}: PageProps) {
  const { locale } = await params
  const utmParams = await searchParams
  
  // Validate locale
  if (locale !== 'ko' && locale !== 'ja') {
    notFound()
  }

  const language = locale as Language
  
  // Fetch series data
  const series = await getSeries(language)
  
  return (
    <LandingPage 
      series={series} 
      language={language}
      utmParams={utmParams}
    />
  )
}

export async function generateStaticParams() {
  return [
    { locale: 'ko' },
    { locale: 'ja' }
  ]
}