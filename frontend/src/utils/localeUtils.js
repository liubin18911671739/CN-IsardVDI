export function resolveLocale (storedLocale) {
  if (!storedLocale || storedLocale.startsWith('zh')) {
    return 'ch'
  }
  return storedLocale === 'en' ? 'en' : 'ch'
}

export function momentLocale (locale) {
  return locale === 'ch' ? 'zh-cn' : 'en'
}
