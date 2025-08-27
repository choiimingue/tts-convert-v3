export interface Series {
  id: string
  title: string
  description?: string
  cover_image_url?: string
  language: 'ko' | 'ja'
  created_at: string
  updated_at: string
}

export interface Episode {
  id: string
  series_id: string
  episode_number: number
  title: string
  audio_file_url?: string
  duration?: number
  file_size?: number
  created_at: string
  updated_at: string
}

export interface UserProgress {
  id: string
  user_id?: string
  episode_id: string
  progress_seconds: number
  completed: boolean
  created_at: string
  updated_at: string
}

export interface EmailSubscription {
  id: string
  email: string
  language: 'ko' | 'ja'
  subscribed_at: string
}

export interface Database {
  public: {
    Tables: {
      series: {
        Row: Series
        Insert: Omit<Series, 'id' | 'created_at' | 'updated_at'>
        Update: Partial<Omit<Series, 'id' | 'created_at' | 'updated_at'>>
      }
      episodes: {
        Row: Episode
        Insert: Omit<Episode, 'id' | 'created_at' | 'updated_at'>
        Update: Partial<Omit<Episode, 'id' | 'created_at' | 'updated_at'>>
      }
      user_progress: {
        Row: UserProgress
        Insert: Omit<UserProgress, 'id' | 'created_at' | 'updated_at'>
        Update: Partial<Omit<UserProgress, 'id' | 'created_at' | 'updated_at'>>
      }
      email_subscriptions: {
        Row: EmailSubscription
        Insert: Omit<EmailSubscription, 'id' | 'subscribed_at'>
        Update: Partial<Omit<EmailSubscription, 'id' | 'subscribed_at'>>
      }
    }
  }
}