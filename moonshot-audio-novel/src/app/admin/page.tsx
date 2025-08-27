'use client'

import { useState } from 'react'
import { uploadAudioFile, uploadCoverImage, getAudioDuration } from '@/lib/storage'
import { createSeries, createEpisode, getSeries } from '@/lib/api/database'
import { Series } from '@/lib/types/database'

export default function AdminPage() {
  const [series, setSeries] = useState<Series[]>([])
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')

  const [seriesForm, setSeriesForm] = useState({
    title: '',
    description: '',
    language: 'ko' as 'ko' | 'ja'
  })

  const [episodeForm, setEpisodeForm] = useState({
    seriesId: '',
    episodeNumber: 1,
    title: '',
    audioFile: null as File | null
  })

  const [coverImage, setCoverImage] = useState<File | null>(null)

  const loadSeries = async () => {
    const data = await getSeries('ko')
    const jaData = await getSeries('ja')
    setSeries([...data, ...jaData])
  }

  const handleCreateSeries = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setMessage('')

    try {
      let coverImageUrl = ''
      
      if (coverImage) {
        const fileName = `${Date.now()}-${coverImage.name}`
        const result = await uploadCoverImage(coverImage, fileName)
        
        if (!result.success) {
          throw new Error(result.error || 'Cover image upload failed')
        }
        
        coverImageUrl = result.url || ''
      }

      const newSeries = await createSeries({
        title: seriesForm.title,
        description: seriesForm.description,
        language: seriesForm.language,
        cover_image_url: coverImageUrl
      })

      if (newSeries) {
        setMessage('시리즈가 성공적으로 생성되었습니다.')
        setSeriesForm({ title: '', description: '', language: 'ko' })
        setCoverImage(null)
        await loadSeries()
      } else {
        setMessage('시리즈 생성에 실패했습니다.')
      }
    } catch (error) {
      setMessage(error instanceof Error ? error.message : '오류가 발생했습니다.')
    } finally {
      setLoading(false)
    }
  }

  const handleCreateEpisode = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setMessage('')

    try {
      if (!episodeForm.audioFile) {
        throw new Error('오디오 파일을 선택해주세요.')
      }

      const fileName = `${Date.now()}-${episodeForm.audioFile.name}`
      const uploadResult = await uploadAudioFile(episodeForm.audioFile, fileName)
      
      if (!uploadResult.success) {
        throw new Error(uploadResult.error || 'Audio upload failed')
      }

      const duration = await getAudioDuration(episodeForm.audioFile)

      const newEpisode = await createEpisode({
        series_id: episodeForm.seriesId,
        episode_number: episodeForm.episodeNumber,
        title: episodeForm.title,
        audio_file_url: uploadResult.url || '',
        duration: Math.round(duration),
        file_size: episodeForm.audioFile.size
      })

      if (newEpisode) {
        setMessage('에피소드가 성공적으로 생성되었습니다.')
        setEpisodeForm({
          seriesId: episodeForm.seriesId,
          episodeNumber: episodeForm.episodeNumber + 1,
          title: '',
          audioFile: null
        })
      } else {
        setMessage('에피소드 생성에 실패했습니다.')
      }
    } catch (error) {
      setMessage(error instanceof Error ? error.message : '오류가 발생했습니다.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-8 text-gray-900">관리자 패널</h1>
        
        {message && (
          <div className={`mb-6 p-4 rounded-lg ${
            message.includes('성공') ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
          }`}>
            {message}
          </div>
        )}

        <div className="grid md:grid-cols-2 gap-8">
          {/* 시리즈 생성 */}
          <div className="bg-white p-6 rounded-lg shadow">
            <h2 className="text-xl font-semibold mb-4">새 시리즈 생성</h2>
            
            <form onSubmit={handleCreateSeries} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  제목
                </label>
                <input
                  type="text"
                  required
                  value={seriesForm.title}
                  onChange={(e) => setSeriesForm({...seriesForm, title: e.target.value})}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  설명
                </label>
                <textarea
                  value={seriesForm.description}
                  onChange={(e) => setSeriesForm({...seriesForm, description: e.target.value})}
                  rows={3}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  언어
                </label>
                <select
                  value={seriesForm.language}
                  onChange={(e) => setSeriesForm({...seriesForm, language: e.target.value as 'ko' | 'ja'})}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="ko">한국어</option>
                  <option value="ja">일본어</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  커버 이미지
                </label>
                <input
                  type="file"
                  accept="image/*"
                  onChange={(e) => setCoverImage(e.target.files?.[0] || null)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? '생성 중...' : '시리즈 생성'}
              </button>
            </form>
          </div>

          {/* 에피소드 생성 */}
          <div className="bg-white p-6 rounded-lg shadow">
            <h2 className="text-xl font-semibold mb-4">새 에피소드 생성</h2>
            
            <button
              onClick={loadSeries}
              className="mb-4 text-blue-600 hover:text-blue-800 text-sm"
            >
              시리즈 목록 새로고침
            </button>

            <form onSubmit={handleCreateEpisode} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  시리즈 선택
                </label>
                <select
                  required
                  value={episodeForm.seriesId}
                  onChange={(e) => setEpisodeForm({...episodeForm, seriesId: e.target.value})}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="">시리즈를 선택하세요</option>
                  {series.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.title} ({s.language})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  에피소드 번호
                </label>
                <input
                  type="number"
                  required
                  min="1"
                  value={episodeForm.episodeNumber}
                  onChange={(e) => setEpisodeForm({...episodeForm, episodeNumber: parseInt(e.target.value)})}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  에피소드 제목
                </label>
                <input
                  type="text"
                  required
                  value={episodeForm.title}
                  onChange={(e) => setEpisodeForm({...episodeForm, title: e.target.value})}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  오디오 파일
                </label>
                <input
                  type="file"
                  accept="audio/*"
                  required
                  onChange={(e) => setEpisodeForm({...episodeForm, audioFile: e.target.files?.[0] || null})}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full bg-green-600 text-white py-2 px-4 rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? '업로드 중...' : '에피소드 생성'}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  )
}