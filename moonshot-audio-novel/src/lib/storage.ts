import { supabase } from './supabase'

export const STORAGE_BUCKET = 'audio-files'
export const COVERS_BUCKET = 'cover-images'

export interface UploadResult {
  success: boolean
  url?: string
  error?: string
}

export async function uploadAudioFile(file: File, fileName: string): Promise<UploadResult> {
  try {
    const { data, error } = await supabase.storage
      .from(STORAGE_BUCKET)
      .upload(`audio/${fileName}`, file, {
        cacheControl: '3600',
        upsert: false
      })

    if (error) {
      return { success: false, error: error.message }
    }

    const { data: { publicUrl } } = supabase.storage
      .from(STORAGE_BUCKET)
      .getPublicUrl(data.path)

    return { success: true, url: publicUrl }
  } catch (error) {
    return { 
      success: false, 
      error: error instanceof Error ? error.message : 'Upload failed' 
    }
  }
}

export async function uploadCoverImage(file: File, fileName: string): Promise<UploadResult> {
  try {
    const { data, error } = await supabase.storage
      .from(COVERS_BUCKET)
      .upload(`covers/${fileName}`, file, {
        cacheControl: '3600',
        upsert: false
      })

    if (error) {
      return { success: false, error: error.message }
    }

    const { data: { publicUrl } } = supabase.storage
      .from(COVERS_BUCKET)
      .getPublicUrl(data.path)

    return { success: true, url: publicUrl }
  } catch (error) {
    return { 
      success: false, 
      error: error instanceof Error ? error.message : 'Upload failed' 
    }
  }
}

export async function deleteAudioFile(fileName: string): Promise<boolean> {
  try {
    const { error } = await supabase.storage
      .from(STORAGE_BUCKET)
      .remove([`audio/${fileName}`])

    return !error
  } catch (error) {
    return false
  }
}

export async function deleteCoverImage(fileName: string): Promise<boolean> {
  try {
    const { error } = await supabase.storage
      .from(COVERS_BUCKET)
      .remove([`covers/${fileName}`])

    return !error
  } catch (error) {
    return false
  }
}

export function getAudioDuration(file: File): Promise<number> {
  return new Promise((resolve, reject) => {
    const audio = new Audio()
    audio.onloadedmetadata = () => {
      resolve(audio.duration)
    }
    audio.onerror = () => {
      reject(new Error('Failed to load audio metadata'))
    }
    audio.src = URL.createObjectURL(file)
  })
}