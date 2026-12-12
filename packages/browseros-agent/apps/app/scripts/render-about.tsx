/**
 * Render the real About GalaxyOS screen to static HTML for visual review.
 *
 * Same honesty rule as render-tokens.tsx: these are the app's own components
 * and stylesheet, server-rendered. There is no WXT bridge and no running
 * browser behind this, so it is a component render, not a screenshot of the
 * application in use.
 *
 * Run from packages/browseros-agent/apps/app:
 *   bun scripts/render-about.tsx
 */
import { readFileSync, writeFileSync } from 'node:fs'
import { createElement as h } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { AboutPage } from '@/screens/about/AboutPage'

const css = readFileSync('/tmp/compiled.css', 'utf8')

function page(dark: boolean) {
  const body = renderToStaticMarkup(h(AboutPage))
  return `<!doctype html>
<html lang="en" class="${dark ? 'dark' : ''}">
<head>
<meta charset="utf-8">
<title>About GalaxyOS (${dark ? 'dark' : 'light'})</title>
<style>${css}</style>
</head>
<body class="bg-background text-foreground font-sans antialiased">
${body}
</body>
</html>`
}

writeFileSync('/tmp/render/about-dark.html', page(true))
writeFileSync('/tmp/render/about-light.html', page(false))
process.stdout.write('wrote /tmp/render/about-{dark,light}.html\n')
