import koTranslations from './locales/ko.json'
import jaTranslations from './locales/ja.json'

export type Language = 'ko' | 'ja'

export const translations = {
  ko: koTranslations,
  ja: jaTranslations
}

export function getTranslation(lang: Language, key: string): string {
  const keys = key.split('.')
  let value: any = translations[lang]
  
  for (const k of keys) {
    if (value && typeof value === 'object' && k in value) {
      value = value[k]
    } else {
      return key
    }
  }
  
  return typeof value === 'string' ? value : key
}

export function useTranslation(lang: Language) {
  return {
    t: (key: string) => getTranslation(lang, key)
  }
}