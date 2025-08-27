'use client'

import { useEffect } from 'react'
import { initGA4, initAmplitude } from '@/lib/analytics'

export function AnalyticsProvider() {
  useEffect(() => {
    initGA4()
    initAmplitude()
  }, [])

  return null
}