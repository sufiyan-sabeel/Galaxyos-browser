import { describe, expect, it } from 'bun:test'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { AboutPage } from './AboutPage'

/**
 * About GalaxyOS carries content the product brief fixes and the AGPL requires.
 * These assertions are deliberately literal: if someone rewrites the copy, the
 * test should fail and force a decision rather than silently drop the
 * attribution or the network-source offer.
 */
describe('AboutPage', () => {
  const html = renderToStaticMarkup(createElement(AboutPage))

  it('names the product and the tagline from the brief', () => {
    expect(html).toContain('GalaxyOS Browser')
    expect(html).toContain(
      'An intelligent browsing experience, designed for everyone.',
    )
  })

  it('credits the creator with working profile links', () => {
    expect(html).toContain('Umaiz Sufiyan')
    expect(html).toContain('https://github.com/sabeel-sufiyan')
    expect(html).toContain('https://instagram.com/umaizsufiyan.78')
  })

  it('keeps the upstream attribution the licence requires', () => {
    expect(html).toContain('derivative work')
    expect(html).toContain('https://github.com/browseros-ai/BrowserOS')
    expect(html).toContain('AGPL-3.0')
  })

  it('offers the corresponding source, as AGPL section 13 requires', () => {
    expect(html).toContain('https://github.com/sufiyan-sabeel/Galaxyos-browser')
    expect(html.toLowerCase()).toContain('corresponding source')
  })

  it('does not claim telemetry or free unlimited AI', () => {
    const lower = html.toLowerCase()
    expect(lower).not.toContain('free unlimited')
    expect(lower).not.toContain('no telemetry, ever')
    expect(html).toContain('adds no telemetry of its own')
  })

  it('loads the Guardian from the bundle, not from an external host', () => {
    expect(html).toContain('/guardian/')
    expect(html).not.toMatch(/https?:\/\/[^"]*guardian/i)
  })
})
