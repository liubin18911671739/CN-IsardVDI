import { getViewerGuideUrl } from '../docsUtils'

const docsUrl = 'https://cyc.yiyun.chat:8443/demo/isardvdi/docs/'

describe('getViewerGuideUrl', () => {
  it('returns the Chinese guide without a locale prefix', () => {
    expect(getViewerGuideUrl(docsUrl, 'ch')).toBe(`${docsUrl}user/viewers/viewers/`)
  })

  it('returns the English guide under /en/', () => {
    expect(getViewerGuideUrl(docsUrl, 'en')).toBe(`${docsUrl}en/user/viewers/viewers/`)
  })

  it('normalizes a documentation URL without a trailing slash', () => {
    expect(getViewerGuideUrl(docsUrl.replace(/\/$/, ''), 'ch')).toBe(`${docsUrl}user/viewers/viewers/`)
  })
})
