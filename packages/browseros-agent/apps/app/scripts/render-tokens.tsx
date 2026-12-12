/**
 * Render the REAL GalaxyOS UI primitives to static HTML, for visual review.
 *
 * This is not a mockup and it is not the running browser:
 *   - the components are the app's own files, imported unchanged
 *   - the stylesheet is the app's own global.css, compiled by Tailwind
 *   - what is missing is the runtime: no WXT bridge, no chrome.browserOS
 *     APIs, no agent server. Interactive state is whatever SSR produces.
 *
 * Run from packages/browseros-agent/apps/app:
 *   bun scripts/render-tokens.tsx
 */
import { readFileSync, writeFileSync } from 'node:fs'
import { createElement as h } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'

import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Kbd } from '@/components/ui/kbd'
import { Progress } from '@/components/ui/progress'
import { Separator } from '@/components/ui/separator'

const swatches = [
  ['background', 'var(--background)'],
  ['card', 'var(--card)'],
  ['muted', 'var(--muted)'],
  ['accent', 'var(--accent)'],
  ['border', 'var(--border)'],
  ['primary', 'var(--primary)'],
  ['accent-brand', 'var(--accent-brand)'],
  ['foreground', 'var(--foreground)'],
  ['muted-foreground', 'var(--muted-foreground)'],
  ['destructive', 'var(--destructive)'],
]

function Swatches() {
  return h(
    'div',
    { className: 'flex flex-wrap gap-2' },
    ...swatches.map(([name, v]) =>
      h(
        'div',
        { key: name, className: 'flex flex-col gap-1' },
        h('div', {
          className: 'h-10 w-16 rounded-md border border-border',
          style: { background: v },
        }),
        h(
          'span',
          { className: 'text-muted-foreground text-[10px] leading-tight' },
          name,
        ),
      ),
    ),
  )
}

function Specimen() {
  return h(
    'div',
    { className: 'mx-auto flex max-w-3xl flex-col gap-5 p-8' },
    h(
      'div',
      { className: 'flex items-center justify-between' },
      h(
        'div',
        null,
        h(
          'h1',
          { className: 'font-semibold text-2xl tracking-tight' },
          'GalaxyOS',
        ),
        h(
          'p',
          { className: 'text-muted-foreground text-sm' },
          'Design token specimen — real components, real stylesheet',
        ),
      ),
      h(Badge, { variant: 'secondary' }, 'v0.1.1'),
    ),

    h(Swatches),

    h(
      Card,
      null,
      h(
        CardHeader,
        null,
        h(CardTitle, null, 'Buttons'),
        h(
          CardDescription,
          null,
          'Default, secondary, outline, ghost, destructive',
        ),
      ),
      h(
        CardContent,
        { className: 'flex flex-wrap items-center gap-2' },
        h(Button, null, 'Ask Galaxy AI'),
        h(Button, { variant: 'secondary' }, 'Secondary'),
        h(Button, { variant: 'outline' }, 'Outline'),
        h(Button, { variant: 'ghost' }, 'Ghost'),
        h(Button, { variant: 'destructive' }, 'Delete'),
        h(Button, { size: 'sm' }, 'Small'),
      ),
      h(
        CardFooter,
        { className: 'gap-2' },
        h(Badge, null, 'Default'),
        h(Badge, { variant: 'secondary' }, 'Secondary'),
        h(Badge, { variant: 'outline' }, 'Outline'),
        h(Badge, { variant: 'destructive' }, 'Destructive'),
      ),
    ),

    h(
      Card,
      null,
      h(
        CardHeader,
        null,
        h(CardTitle, null, 'Inputs and progress'),
        h(
          CardDescription,
          null,
          'Focus ring uses --ring, which is celestial blue',
        ),
      ),
      h(
        CardContent,
        { className: 'flex flex-col gap-3' },
        h(Input, { placeholder: 'Search or enter address', defaultValue: '' }),
        h(Progress, { value: 62 }),
        h(
          'div',
          {
            className: 'flex items-center gap-2 text-muted-foreground text-xs',
          },
          'Open command bar with',
          h(Kbd, null, 'Ctrl'),
          h(Kbd, null, 'K'),
        ),
      ),
    ),

    h(Separator),

    h(
      Alert,
      null,
      h(AlertTitle, null, 'Galaxy AI needs a provider'),
      h(
        AlertDescription,
        null,
        'Bring your own key. Nothing is sent anywhere until you choose a provider.',
      ),
    ),
  )
}

function page(dark: boolean) {
  const css = readFileSync('/tmp/compiled.css', 'utf8')
  return `<!doctype html>
<html lang="en" class="${dark ? 'dark' : ''}">
<head>
<meta charset="utf-8">
<title>GalaxyOS token specimen (${dark ? 'dark' : 'light'})</title>
<style>${css}</style>
</head>
<body class="bg-background text-foreground font-sans antialiased">
${renderToStaticMarkup(h(Specimen))}
</body>
</html>`
}

writeFileSync('/tmp/render/specimen-dark.html', page(true))
writeFileSync('/tmp/render/specimen-light.html', page(false))
process.stdout.write('wrote /tmp/render/specimen-{dark,light}.html\n')
