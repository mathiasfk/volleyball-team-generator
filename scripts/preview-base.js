export function previewBase(value = process.env.PREVIEW_BASE) {
  if (!value) return '/'
  if (!/^\/preview\/pr-[1-9][0-9]*\/$/.test(value)) {
    throw new Error('PREVIEW_BASE must be /preview/pr-<number>/')
  }
  return value
}
