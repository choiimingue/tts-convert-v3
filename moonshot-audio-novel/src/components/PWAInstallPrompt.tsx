'use client'

import { useEffect } from 'react'
import { usePWAStore } from '@/lib/store'

export default function PWAInstallPrompt() {
  const {
    showInstallPrompt,
    isInstallable,
    deferredPrompt,
    setShowInstallPrompt,
    setIsInstallable,
    setDeferredPrompt,
    dismissInstallPrompt
  } = usePWAStore()

  useEffect(() => {
    const handleBeforeInstallPrompt = (e: Event) => {
      e.preventDefault()
      setDeferredPrompt(e)
      setIsInstallable(true)
      
      setTimeout(() => {
        setShowInstallPrompt(true)
      }, 3000)
    }

    const handleAppInstalled = () => {
      setIsInstallable(false)
      setShowInstallPrompt(false)
      setDeferredPrompt(null)
    }

    window.addEventListener('beforeinstallprompt', handleBeforeInstallPrompt)
    window.addEventListener('appinstalled', handleAppInstalled)

    if (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) {
      setIsInstallable(false)
      setShowInstallPrompt(false)
    }

    return () => {
      window.removeEventListener('beforeinstallprompt', handleBeforeInstallPrompt)
      window.removeEventListener('appinstalled', handleAppInstalled)
    }
  }, [setDeferredPrompt, setIsInstallable, setShowInstallPrompt])

  const handleInstall = async () => {
    if (!deferredPrompt) return

    deferredPrompt.prompt()
    const { outcome } = await deferredPrompt.userChoice

    if (outcome === 'accepted') {
      setShowInstallPrompt(false)
    }
    setDeferredPrompt(null)
  }

  if (!showInstallPrompt || !isInstallable) return null

  return (
    <div className="fixed bottom-4 left-4 right-4 bg-blue-600 text-white rounded-lg p-4 shadow-lg z-50 md:left-auto md:right-4 md:w-80">
      <div className="flex items-center justify-between">
        <div className="flex-1">
          <h3 className="font-semibold text-sm">앱으로 설치하기</h3>
          <p className="text-xs opacity-90 mt-1">
            홈 화면에 추가하여 더 편리하게 이용하세요
          </p>
        </div>
        <div className="flex gap-2 ml-4">
          <button
            onClick={dismissInstallPrompt}
            className="text-xs px-2 py-1 text-blue-100 hover:text-white"
          >
            닫기
          </button>
          <button
            onClick={handleInstall}
            className="text-xs px-3 py-1 bg-white text-blue-600 rounded hover:bg-blue-50"
          >
            설치
          </button>
        </div>
      </div>
    </div>
  )
}