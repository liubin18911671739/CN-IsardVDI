import { isValidName } from '../validationUtils'

describe('isValidName', () => {
  it('accepts Chinese and mixed-language names', () => {
    expect(isValidName('中文模板')).toBe(true)
    expect(isValidName('Ubuntu-22.04 测试模板')).toBe(true)
  })

  it('keeps accepting existing allowed characters', () => {
    expect(isValidName('Acceptance_Template.v2')).toBe(true)
  })

  it('rejects path separators', () => {
    expect(isValidName('../模板')).toBe(false)
    expect(isValidName('模板/一')).toBe(false)
  })
})
