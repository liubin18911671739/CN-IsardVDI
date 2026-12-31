const namePattern = /^[-_àèìòùáéíóúñçÀÈÌÒÙÁÉÍÓÚÑÇ .a-zA-Z0-9\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF]+$/

export function isValidName (value) {
  return namePattern.test(value)
}
