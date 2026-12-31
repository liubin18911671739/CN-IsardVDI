import { momentLocale, resolveLocale } from '../localeUtils'

describe('resolveLocale', () => {
  it('defaults to the Chinese locale', () => {
    expect(resolveLocale(undefined)).toBe('ch')
    expect(resolveLocale('')).toBe('ch')
  })

  it('maps legacy browser locale values to the bundled Chinese locale', () => {
    expect(resolveLocale('zh')).toBe('ch')
    expect(resolveLocale('zh-CN')).toBe('ch')
    expect(resolveLocale('zh-Hans')).toBe('ch')
  })

  it('preserves an explicit language selection', () => {
    expect(resolveLocale('ch')).toBe('ch')
    expect(resolveLocale('en')).toBe('en')
  })
})

describe('momentLocale', () => {
  it('uses the Moment locale name for Chinese', () => {
    expect(momentLocale('ch')).toBe('zh-cn')
    expect(momentLocale('en')).toBe('en')
  })
})
