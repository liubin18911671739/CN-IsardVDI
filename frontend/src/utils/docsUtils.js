export function getViewerGuideUrl (documentationUrl, language) {
  const baseUrl = (documentationUrl || '').replace(/\/?$/, '/')
  const localePath = language === 'ch' ? '' : 'en/'
  return `${baseUrl}${localePath}user/viewers/viewers/`
}
