import { supabase } from '@/lib/supabase'
import { Series, Episode, Database } from '@/lib/types/database'

export async function createSeries(series: Database['public']['Tables']['series']['Insert']): Promise<Series | null> {
  const { data, error } = await supabase
    .from('series')
    .insert(series as any)
    .select()
    .single()

  if (error) {
    console.error('Error creating series:', error)
    return null
  }

  return data
}

export async function getSeries(language: 'ko' | 'ja' = 'ko'): Promise<Series[]> {
  const { data, error } = await supabase
    .from('series')
    .select('*')
    .eq('language', language)
    .order('created_at', { ascending: false })

  if (error) {
    console.error('Error fetching series:', error)
    return []
  }

  return data || []
}

export async function getSeriesById(id: string): Promise<Series | null> {
  const { data, error } = await supabase
    .from('series')
    .select('*')
    .eq('id', id)
    .single()

  if (error) {
    console.error('Error fetching series:', error)
    return null
  }

  return data
}

export async function createEpisode(episode: Database['public']['Tables']['episodes']['Insert']): Promise<Episode | null> {
  const { data, error } = await supabase
    .from('episodes')
    .insert(episode as any)
    .select()
    .single()

  if (error) {
    console.error('Error creating episode:', error)
    return null
  }

  return data
}

export async function getEpisodesBySeriesId(seriesId: string): Promise<Episode[]> {
  const { data, error } = await supabase
    .from('episodes')
    .select('*')
    .eq('series_id', seriesId)
    .order('episode_number', { ascending: true })

  if (error) {
    console.error('Error fetching episodes:', error)
    return []
  }

  return data || []
}

export async function getEpisodeById(id: string): Promise<Episode | null> {
  const { data, error } = await supabase
    .from('episodes')
    .select('*')
    .eq('id', id)
    .single()

  if (error) {
    console.error('Error fetching episode:', error)
    return null
  }

  return data
}

export async function updateEpisode(
  id: string, 
  updates: Database['public']['Tables']['episodes']['Update']
): Promise<Episode | null> {
  const { data, error } = await supabase
    .from('episodes')
    .update(updates as any)
    .eq('id', id)
    .select()
    .single()

  if (error) {
    console.error('Error updating episode:', error)
    return null
  }

  return data
}

export async function saveUserProgress(
  userId: string,
  episodeId: string,
  progressSeconds: number,
  completed: boolean = false
): Promise<boolean> {
  const { error } = await supabase
    .from('user_progress')
    .upsert({
      user_id: userId,
      episode_id: episodeId,
      progress_seconds: progressSeconds,
      completed
    }, {
      onConflict: 'user_id,episode_id'
    })

  if (error) {
    console.error('Error saving user progress:', error)
    return false
  }

  return true
}

export async function subscribeEmail(email: string, language: 'ko' | 'ja' = 'ko'): Promise<boolean> {
  const { error } = await supabase
    .from('email_subscriptions')
    .insert({
      email,
      language
    })

  if (error) {
    console.error('Error subscribing email:', error)
    return false
  }

  return true
}