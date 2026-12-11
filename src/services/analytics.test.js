// @vitest-environment happy-dom
import { afterEach, describe, expect, it, vi } from 'vitest'

import { gtag } from './analytics.js'

vi.mock('@/i18n.js', () => ({ default: { language: 'pt' } }))

describe('analytics event privacy', () => {
  afterEach(() => {
    window.dataLayer.length = 0
    vi.restoreAllMocks()
  })

  it('omits player names from the data layer and debug log without mutating the input', () => {
    const debug = vi.spyOn(console, 'log').mockImplementation(() => {})
    const params = {
      participant_name: 'Test Player',
      previous_name: 'Previous Test Player',
      new_name: 'New Test Player',
      is_duplicate: false,
      new_weight: 3,
    }
    const safeParams = { is_duplicate: false, new_weight: 3, language: 'pt' }

    gtag('event', 'edit_participant_save', params)

    expect(Array.from(window.dataLayer.at(-1))).toEqual(['event', 'edit_participant_save', safeParams])
    expect(debug).toHaveBeenCalledWith('[debug]:', 'event', 'edit_participant_save', safeParams)
    expect(params.new_name).toBe('New Test Player')
  })

  it('keeps draw completion counts intact', () => {
    vi.spyOn(console, 'log').mockImplementation(() => {})
    const params = { participant_count: 12, new_teams_count: 2, new_bench_players_count: 0 }

    gtag('event', 'draw_team', params)

    expect(Array.from(window.dataLayer.at(-1))).toEqual([
      'event', 'draw_team', { ...params, language: 'pt' },
    ])
  })
})
